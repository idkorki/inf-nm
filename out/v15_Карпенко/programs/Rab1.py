# coding: utf-8
# Практическая работа №1. Решение краевой задачи методом конечных разностей
#   y'' + p(x)*y = f(x),  y(0)=g1, y(l)=g2
#   p(x) = -s/(l^2+4x(l-x)),  f(x) = -c*[2 - p(x)*x*(l-x)],  c=(s+g)/25
import numpy as np
import matplotlib.pyplot as plt
s=float(input("Введите s; "))
g=float(input("Введите g; "))
y0=float(input("Введите y0; "))
y1=float(input("Введите y1; "))
dl=float(input("Введите dl; "))
n=int(input("Введите n; "))
c=(s+g)/25
h=dl/(n-1.)
A=np.zeros((n,n))
B=np.zeros(n)
X=np.zeros(n)
A[0][0]=1
A[n-1][n-1]=1
B[0]=y0
B[n-1]=y1
X[n-1]=dl
for i in range (1,n-1):
    A[i][i-1]=1
    A[i][i+1]=1
    x=h*i
    p=-s/(dl**2+4*x*(dl-x))
    f=-c*(2-p*x*(dl-x))
    A[i][i]=-2+h**2*p
    B[i]=h**2*f
    X[i]=x
print('A')
for i in range (0,n):
    for j in range (0,n):
        print('%6.3f'%A[i][j],end=' ')
    print('')
print('')
print('B')
for i in range (0,n):
    print('%6.3f'%B[i],end=' ')
Y=np.linalg.solve(A,B)
print('')
print('X')
for i in range (0,n):
    print('%6.3f'%X[i],end=' ')
print('')
print('Y')
for i in range (0,n):
    print('%6.3f'%Y[i],end=' ')
print('')
plt.figure(figsize=(8,3))
plt.title('Вариант № %d    n= %d'%(s,n))
plt.xlabel('X')
plt.ylabel('Y')
plt.plot(X,-Y,'b-*')
plt.grid()
plt.show()
