# coding: utf-8
# Практическая работа №3. Краевая задача Дирихле для уравнения Пуассона
#   Uxx+Uyy = c,  c=-8(s/l1+g/l2)
#   U(0,y)=U(l1,y)=4g/l2*y*(l2-y),  U(x,0)=U(x,l2)=4s/l1*x*(l1-x)
import numpy as np
import matplotlib.pyplot as plt
s=int(input(" Введите s="))
g=int(input(" Введите g="))
n1=int(input(" Введите n1="))
n2=int(input(" Введите n2="))
dl1=float(input(" Введите dl1="))
dl2=float(input(" Введите dl2="))
Nmax=int(input(" Введите Nmax="))
eps1=float(input(" Введите погрешность eps1="))
V1=int(input(" Введите V1="))
V2=int(input(" Введите V2="))
V3=int(input(" Введите V3="))
c=-8*(s/dl1+g/dl2)
h1=dl1/n1
h2=dl2/n2
U=np.zeros((n2+1,n1+1))
for i in range (0,n2+1):
    y=h2*i
    for j in range (0,n1+1):
        x=h1*j
        U[i][j]=0.
        if (j==0) or (j==n1):
            U[i][j]=4*g/dl2*y*(dl2-y)
        if (i==0) or (i==n2):
            U[i][j]=4*s/dl1*x*(dl1-x)
k=0
id=0
while id==0:
    z=0.
    for i in range (1,n2):
        for j in range (1,n1):
            r=U[i][j]
            U[i][j]=((U[i-1][j]+U[i+1][j])/h2**2+
                     (U[i][j-1]+U[i][j+1])/h1**2-c)/(2/h1**2+2/h2**2)
            z=z+abs(U[i][j]-r)
    k+=1
    if (z<eps1) or (k>=Nmax):
        id=1
print('Количество итераций k=',k)
print('Решение U')
for i in range (0,n2+1):
    for j in range (0,n1+1):
        print('%6.2f'%U[i][j],end=' ')
    print('')
xval=np.linspace(0,dl1,n1+1)
yval=np.linspace(0,dl2,n2+1)
X,Y=np.meshgrid(xval,yval)
# V=0 - (0,0,?)  V=1 - (l1,0,?)  V=2 - (l1,l2,?)  V=3 - (0,l2,?)
azim=[-135,-45,45,135]
fig=plt.figure(figsize=(12,10))
ax=fig.add_subplot(2,2,1,projection='3d')        # точки
ax.scatter(X,Y,U,s=60,marker='*',c='red')
ax.view_init(elev=30,azim=azim[V1])
ax.set_title('точки, V1=%d'%V1)
ax=fig.add_subplot(2,2,2,projection='3d')        # каркас
ax.plot_wireframe(X,Y,U,color='blue')
ax.view_init(elev=30,azim=azim[V2])
ax.set_title('каркас, V2=%d'%V2)
ax=fig.add_subplot(2,2,3,projection='3d')        # поверхность
ax.plot_surface(X,Y,U,color='green')
ax.view_init(elev=30,azim=azim[V3])
ax.set_title('поверхность, V3=%d'%V3)
for ax in fig.axes:
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_zlabel('U(X,Y)')
fig.suptitle('Вариант № %d   n1=%d  n2=%d'%(s,n1,n2))
plt.show()
