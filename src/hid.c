#include <IOKit/hid/IOHIDManager.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static IOHIDDeviceRef dev;
static int slow;
static int number(IOHIDDeviceRef d, CFStringRef key) {
  int value = -1;
  CFTypeRef p = IOHIDDeviceGetProperty(d, key);
  if (p && CFGetTypeID(p) == CFNumberGetTypeID())
    CFNumberGetValue(p, kCFNumberIntType, &value);
  return value;
}
static int matches(IOHIDDeviceRef d) {
  CFTypeRef name = IOHIDDeviceGetProperty(d, CFSTR("Product"));
  CFTypeRef bus = IOHIDDeviceGetProperty(d, CFSTR("Transport"));
  return name && bus && CFEqual(bus, CFSTR("USB")) &&
         CFEqual(name, CFSTR("K1-Keyboard")) &&
         number(d, CFSTR("VendorID")) == 1452 &&
         number(d, CFSTR("ProductID")) == 591 &&
         number(d, CFSTR("VersionNumber")) == 278 &&
         number(d, CFSTR("PrimaryUsage")) == 6 &&
         number(d, CFSTR("MaxFeatureReportSize")) == 64;
}
static int sendpage(const uint8_t *p) {
  IOReturn r = IOHIDDeviceSetReport(dev, kIOHIDReportTypeFeature, 0, p, 64);
  usleep(slow ? 20000 : 5000);
  return r == 0;
}
static int getpage(uint8_t *p) {
  CFIndex n = 64;
  IOReturn r = IOHIDDeviceGetReport(dev, kIOHIDReportTypeFeature, 0, p, &n);
  usleep(slow ? 20000 : 1000);
  return !r && n == 64;
}
static int command(int op, int count) {
  uint8_t p[64] = {4, op, [8] = count};
  return sendpage(p);
}
static int finish(void) {
  uint8_t ack[64];
  return command(2, 0) && getpage(ack);
}
static int readled(uint8_t *data) {
  uint8_t p[64];
  if (!command(0x12, 18))
    return 0;
  int ok = getpage(p);
  if (ok && p[0] == 4 && p[1] == 0x12)
    ok = getpage(p);
  if (ok)
    memcpy(data, p, 64);
  for (int i = 1; i < 18 && ok; i++)
    ok = getpage(data + 64 * i);
  return finish() && ok;
}
static int writeled(uint8_t *data) {
  uint8_t ack[64];
  if (!command(0x13, 18))
    return 0;
  int ok = getpage(ack) && ack[0] == 4 && ack[1] == 0x13;
  for (int i = 0; i < 18 && ok; i++)
    ok = sendpage(data + 64 * i);
  return finish() && ok && command(0xf0, 0);
}
int main(int argc, char **argv) {
  slow = getenv("K1_SLOW") != NULL;
  int writing = argc == 2 && !strcmp(argv[1], "write");
  if (!writing && !(argc == 2 && !strcmp(argv[1], "read")))
    return 2;
  IOHIDManagerRef m = IOHIDManagerCreate(NULL, 0);
  IOHIDManagerSetDeviceMatching(m, NULL);
  CFSetRef s = IOHIDManagerCopyDevices(m);
  if (!s)
    return 3;
  const void *devices[CFSetGetCount(s)];
  CFSetGetValues(s, devices);
  for (int i = 0; i < CFSetGetCount(s); i++)
    if (matches((void *)devices[i])) {
      if (dev)
        return 3;
      dev = (void *)devices[i];
    }
  if (!dev)
    return 3;
  IOReturn r = IOHIDDeviceOpen(dev, 0);
  if (r)
    return r == kIOReturnExclusiveAccess ? 5 : 6;
  uint8_t data[1152];
  int ok = writing ? (fread(data, 1, sizeof data, stdin) == sizeof data &&
                      writeled(data))
                   : (readled(data) &&
                      fwrite(data, 1, sizeof data, stdout) == sizeof data);
  IOHIDDeviceClose(dev, 0);
  return ok ? 0 : 7;
}
