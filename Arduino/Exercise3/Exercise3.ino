int b=0;

void setup(){
pinMode(5, OUTPUT);
Serial.begin(9600);
}

void loop()
{
for (b=0; b<=255; b++)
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
