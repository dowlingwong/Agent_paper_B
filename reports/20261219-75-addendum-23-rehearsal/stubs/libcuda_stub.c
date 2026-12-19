#include <string.h>
int cuInit(unsigned int f){ return 0; }
int cuDeviceGetCount(int *c){ *c = 1; return 0; }
int cuDeviceGet(int *d, int o){ *d = 0; return 0; }
int cuDeviceGetUuid(unsigned char *u, int d){
  static const unsigned char v[16] = {0x11,0x11,0x11,0x11,0x22,0x22,0x33,0x33,0x44,0x44,0x55,0x55,0x55,0x55,0x55,0x55};
  memcpy(u, v, 16);
  return 0;
}
