# coding: utf-8
# Практическая работа №4. Задача об изгибе консоли (задача Коши), метод Эйлера
#   y''=M(x)/EJ*((1+y'^2)^3)^0.5, y(0)=0, y'(0)=0
#   M(x)=1/((1+(c*x)^2)^3)^0.5,  EJ=1/c,  c=0.02*(g+s)
import numpy as np
import matplotlib.pyplot as plt
def M(x,c):
    return 1/(((1+(c*x)**2)**3)**0.5)
def F(x,z,c):
    return c*M(x,c)*(((1+z**2)**3)**0.5)
g=int(input("Введите g= "))
s=int(input("Введите s= "))
dl=float(input("Введите dl= "))
N=int(input('Введите N='))
x0=float(input('Введите x0='))
y0=float(input('Введите y0='))
z0=float(input('Введите z0='))
c=0.02*(g+s)
print('c=',round(c,4),' EJ=',round(1/c,4))
h=dl/N
X=np.zeros(N+1)
Y=np.zeros(N+1)
X[0]=x0
Y[0]=y0
print('           x           y           z')
print('%12.6f%12.6f%12.6f'%(x0,y0,z0))
for i in range(0,N):
    z=z0+h*F(x0,z0,c)
    y=y0+h*(z0+z)/2
    x0=x0+h
    z0=z
    y0=y
    print('%12.6f%12.6f%12.6f'%(x0,y0,z0))
    X[i+1]=x0
    Y[i+1]=y0
plt.figure(figsize=(8,3))
plt.title('Вариант № %d   N= %d'%(s,N))
plt.xlabel('X')
plt.ylabel('Y')
plt.plot(X,-Y,'b-*')
plt.grid()
plt.show()
