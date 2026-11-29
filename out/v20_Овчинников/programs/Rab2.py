# coding: utf-8
# Практическая работа №2. Устойчивость сжатого стержня
#   -R(x)*y'' = P*y,  y(0)=0, y(l)=0,   R(x)=(g+s)/2*x*(l-x)
import numpy as np
import matplotlib.pyplot as plt
g=int(input("Введите g; "))
s=int(input("Введите s; "))
dl=int(input("Введите l; "))
n=int(input("Введите n; "))
y0=float(input("Введите y0; "))
y1=float(input("Введите y1; "))
h=dl/(n+1.)
print('h=',h)
A=np.zeros((n,n))
B=np.zeros((n,n))
X=np.zeros(n+2)
X[n+1]=dl
Y=np.zeros(n+2)
Y[0]=y0
Y[n+1]=y1
for i in range (0,n-1):
    A[i+1][i]=-1
    A[i][i+1]=-1
for i in range (0,n):
    x=(i+1)*h
    A[i][i]=2
    B[i][i]=h**2/((g+s)/2*(dl-x)*x)
    X[i+1]=x
print('A')
for i in range (0,n):
    for j in range (0,n):
        print('%6.3f'%A[i][j],end=' ')
    print('')
print('B')
for i in range (0,n):
    for j in range (0,n):
        print('%6.3f'%B[i][j],end=' ')
    print('')
AA=np.linalg.inv(A)
print('AA')
print(AA)
L,y=np.linalg.eig(np.linalg.inv(B).dot(A))
print('')
print('Критические силы')
print('L')
for i in range (0,n):
    print('%6.3f'%L[i].real,end=' ')
print('')
print('Формы потери устойчивости')
print('Y')
for i in range (0,n):
    for j in range (0,n):
        print('%6.3f'%y[i][j].real,end=' ')
    print('')
list_L=list(enumerate(L.real,0))
Lmin=min(list_L, key=lambda i:i[1])   # i[1] - по 2-му индексу, т.е. по значению
print('Lmin')
print((Lmin[0],round(float(Lmin[1]),6)))
v=y[:,Lmin[0]].real
if v.sum()<0:          # собственный вектор определён с точностью до знака
    v=-v
for i in range (0,n):
    Y[i+1]=v[i]
print('')
print('X')
for i in range (0,n+2):
    print('%6.3f'%X[i],end=' ')
print('')
print('Y')
for i in range (0,n+2):
    print('%6.3f'%Y[i],end=' ')
print('')
plt.figure(figsize=(8,3))
plt.title('Вариант № %d   n= %d   Pmin= %.3f'%(s,n,Lmin[1]))
plt.xlabel('X')
plt.ylabel('Y')
plt.plot(X,Y,'b*-')
plt.grid()
plt.show()
