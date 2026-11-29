# coding: utf-8
# Практическая работа №5. Задача теплопроводности (явная схема)
#   du/dt = a*d2u/dx2,  u(0,t)=g, u(l,t)=s,  u(x,0)=g+(g+3s)x-2(g+s)x^2,  l=1
import numpy as np
import matplotlib.pyplot as plt
s=int(input('Введите s:'))
g=int(input('Введите g:'))
n=int(input('Введите n:'))
ng1=int(input('Введите ng1:'))     # ng1, ng2, ng3 - номера шагов
if n!=4:                           # для вывода промежуточных графиков
    ng2=int(input('Введите ng2:'))
    ng3=int(input('Введите ng3:'))
kmax=int(input('Введите kmax:'))
a=float(input('Введите a:'))
h=1./n
tau=h**2/(2*a)
b=tau*a/h**2
print('h=',h,' tau=',tau)
U0=np.zeros(n+1)
U1=np.zeros(n+1)
X=np.zeros(n+1)
for i in range (0,n+1):
    x=i*h
    X[i]=x
    U0[i]=g+(g+3*s)*x-2*(g+s)*x**2      # распределение температуры при t=0
UG0=U0.copy()
UGP1=U0.copy(); UGP2=U0.copy(); UGP3=U0.copy()
print('   k      t      u0 ... un')
for k in range (0,kmax+1):
    t=k*tau
    if (k%10==0) or (k==1) or (k==2) or (k==kmax):
        print('%4d %8.5f '%(k,t),end='')
        for i in range(0,n+1):
            print('%7.3f'%U0[i],end=' ')
        print('')
    if k==ng1: UGP1=U0.copy()
    if n!=4:
        if k==ng2: UGP2=U0.copy()
        if k==ng3: UGP3=U0.copy()
    if k==kmax:
        break
    U1[0]=U0[0]
    U1[n]=U0[n]
    for i in range(1,n):
        U1[i]=U0[i]+b*(U0[i-1]-2*U0[i]+U0[i+1])
    U0=U1.copy()
UGK=U0.copy()
plt.figure(figsize=(8,4))
plt.title('Вариант № %d  Распределение температуры  n=%d'%(s,n))
plt.xlabel('x')
plt.ylabel('u')
plt.plot(X,UG0,'r*-',label='k=0')
plt.plot(X,UGP1,'b',label='k=%d'%ng1)
if n!=4:
    plt.plot(X,UGP2,'c',label='k=%d'%ng2)
    plt.plot(X,UGP3,'m',label='k=%d'%ng3)
plt.plot(X,UGK,'g-.',label='k=%d'%kmax)
plt.legend()
plt.grid()
plt.show()
