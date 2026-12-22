int a=0;
int b=0;

void setup(){
pinMode(3, OUTPUT);
pinMode(5, OUTPUT);
Serial.begin(9600);
}

void loop()
{
  for (int a=0; a<5; a++)
  {
   digitalWrite(3, HIGH);
   delay(300);
   digitalWrite(3, LOW);
   delay(300);
  }
  {
  for (b =0; b<=255; b++)
  {
  analogWrite(5, b);
  b = b+10;
  delay (100);
  }
  for (b = 254; b >=0; b--)
 {
  analogWrite(5, b);
  b = b-10;
  delay (100);
}
}
}