# M5Lib IMU Core2 v0.1
import math

class M5LibIMU:
    VERSION='0.1'
    def __init__(self, imu, alpha=0.15):
        self.imu=imu
        self.alpha=alpha
        self.filtered=None
    def read(self):
        a=self.imu.getAccel()
        x,y,z=float(a[0]),float(a[1]),float(a[2])
        norm=math.sqrt(x*x+y*y+z*z)
        valid=0.85<norm<1.15 and abs(z)>0.17
        if valid:
            if self.filtered is None: self.filtered=(x,y,z)
            else: self.filtered=tuple(v+self.alpha*(w-v) for v,w in zip(self.filtered,(x,y,z)))
            fx,fy,fz=self.filtered
            angles=(math.atan2(fx,abs(fz))*180/math.pi,math.atan2(fy,abs(fz))*180/math.pi)
        else:
            self.filtered=None
            angles=None
        return (x,y,z),norm,angles
