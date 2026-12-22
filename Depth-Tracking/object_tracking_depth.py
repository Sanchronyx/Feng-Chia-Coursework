import argparse
import cv2
import numpy as np
import os
import torch
import torch.nn.functional as F
from torchvision.transforms import Compose
from tqdm import tqdm

import sys
sys.path.append('/content/Depth-Anything')

from depth_anything.dpt import DepthAnything
from depth_anything.util.transform import Resize, NormalizeImage, PrepareForNet

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--img-path', type=str, required=True, help='Path to input image')
    parser.add_argument('--outdir', type=str, default='./output', help='Directory to save the output')
    parser.add_argument('--confidence', type=float, default=0.5, help='Minimum confidence for YOLO detections')
    parser.add_argument('--threshold', type=float, default=0.3, help='Threshold for non-maxima suppression')
    parser.add_argument('--encoder', type=str, default='vitl', choices=['vits', 'vitb', 'vitl'], help='Depth encoder type')
    parser.add_argument('--grayscale', dest='grayscale', action='store_true', help='Save depth as grayscale')
    args = parser.parse_args()

    DEVICE = 'cuda' if torch.cuda.is_available() else 'cpu'

    # Load YOLO
    labelsPath = '/content/YOLO-object-detection-with-OpenCV/yolo-coco/coco.names'
    LABELS = open(labelsPath).read().strip().split("\n")
    np.random.seed(42)
    COLORS = np.random.randint(0, 255, size=(len(LABELS), 3), dtype="uint8")
    weightsPath = '/content/YOLO-object-detection-with-OpenCV/yolo-coco/yolov3.weights'
    configPath = '/content/YOLO-object-detection-with-OpenCV/yolo-coco/yolov3.cfg'
    net = cv2.dnn.readNetFromDarknet(configPath, weightsPath)

    # Load Depth Model
    depth_anything = DepthAnything.from_pretrained(f'LiheYoung/depth_anything_{args.encoder}14').to(DEVICE).eval()

    # Transformation pipeline for depth model
    transform = Compose([
        Resize(width=518, height=518, resize_target=False, keep_aspect_ratio=True,
               ensure_multiple_of=14, resize_method='lower_bound',
               image_interpolation_method=cv2.INTER_CUBIC),
        NormalizeImage(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        PrepareForNet(),
    ])

    os.makedirs(args.outdir, exist_ok=True)

    # Process input image
    raw_image = cv2.imread(args.img_path)
    (H, W) = raw_image.shape[:2]

    # YOLO Object Detection
    blob = cv2.dnn.blobFromImage(raw_image, 1 / 255.0, (416, 416), swapRB=True, crop=False)
    net.setInput(blob)
    layer_outputs = net.forward([net.getLayerNames()[i - 1] for i in net.getUnconnectedOutLayers()])

    boxes, confidences, classIDs = [], [], []

    for output in layer_outputs:
        for detection in output:
            scores = detection[5:]
            classID = np.argmax(scores)
            confidence = scores[classID]
            if confidence > args.confidence:
                box = detection[0:4] * np.array([W, H, W, H])
                (centerX, centerY, width, height) = box.astype("int")
                x = int(centerX - (width / 2))
                y = int(centerY - (height / 2))
                boxes.append([x, y, int(width), int(height)])
                confidences.append(float(confidence))
                classIDs.append(classID)

    idxs = cv2.dnn.NMSBoxes(boxes, confidences, args.confidence, args.threshold)

    # Depth Analysis
    image_rgb = cv2.cvtColor(raw_image, cv2.COLOR_BGR2RGB) / 255.0
    h, w = image_rgb.shape[:2]
    transformed_image = transform({'image': image_rgb})['image']
    transformed_image = torch.from_numpy(transformed_image).unsqueeze(0).to(DEVICE)

    with torch.no_grad():
        depth = depth_anything(transformed_image)

    depth = F.interpolate(depth[None], (h, w), mode='bilinear', align_corners=False)[0, 0]
    depth = (depth - depth.min()) / (depth.max() - depth.min()) * 255.0
    depth = depth.cpu().numpy().astype(np.uint8)

    if args.grayscale:
        depth_image = np.repeat(depth[..., np.newaxis], 3, axis=-1)
    else:
        depth_image = cv2.applyColorMap(depth, cv2.COLORMAP_INFERNO)

    # Overlay Bounding Boxes on Depth Map
    if len(idxs) > 0:
        for i in idxs.flatten():
            (x, y) = (boxes[i][0], boxes[i][1])
            (w, h) = (boxes[i][2], boxes[i][3])
            color = [int(c) for c in COLORS[classIDs[i]]]
            cv2.rectangle(depth_image, (x, y), (x + w, y + h), color, 2)
            text = f"{LABELS[classIDs[i]]}: {confidences[i]:.2f}"
            cv2.putText(depth_image, text, (x, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

    # Save the final image
    output_path = os.path.join(args.outdir, os.path.basename(args.img_path).replace('.', '_combined.'))
    cv2.imwrite(output_path, depth_image)

    print(f"Output saved to {output_path}")
