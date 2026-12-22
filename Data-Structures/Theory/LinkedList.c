// Linked List Sample
#include<stdio.h>
#include<stdlib.h>

typedef struct Node Node;

struct Node {
  int val;
  Node *nxt;
};

// int arr[1000005];
//


int main() {
  Node *head = (Node*)(malloc(sizeof(Node)));
  Node *prePtr = head; 
  int n, val;
  scanf("%d", &n);

  if(!n) return 0;

  scanf("%d", &val);
  prePtr->val = val;
  prePtr->nxt = NULL;

  // 1 2 3
  // prePtr -> 0x111
  // val 1
  // nxt NULL
  //
  // newP -> 0x222
  // val -> val
  // nxt -> NULL
  // prePtr -> nxt = newPtr 
  // 
  // prePtr = newP;    prePtr -> 0x222
  // 

  for(int i = 1; i < n; i++) {
    Node* newP = (Node*)malloc(sizeof(Node));
    newP->nxt = NULL;
    scanf("%d", &val);
    newP->val = val;

    prePtr->nxt = newP;
    // done
    prePtr = newP;
  }


  while(head) {
    printf("head: %p\n", head);
    if(head -> nxt) {
      head = head -> nxt;
    } else {
      break;
    }
  }
  printf("last head: %p\n", head);


  puts("");


  printf("prePtr: %p\n", prePtr);
  return 0;
}