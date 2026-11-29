# coding: utf-8
# Практическая работа №7. Метод конечных элементов (МКЭ)
#   Ф(y) = 1/2*int(EJ*y'^2 + P*y^2)dx - int(M(x)*y)dx -> min,  y(0)=y(l)=0
#   EJ=g/8,  P=48s,  M(x)=(g+s)/25*[2EJ + P*x*(l-x)]
import numpy as np
import matplotlib.pyplot as plt
def M(x,g,s,dl,EJ,P):
    return (g+s)/25.*(2*EJ+P*x*(dl-x))
# Задание неизвестных
s=float(input("Введите s; "))
g=float(input("Введите g; "))
dl=float(input("Введите dl; "))
n=int(input("Введите n; "))
EJ=g/8
P=48*s
# Формирование глобальной матрицы жёсткости и вектора нагрузок
Kg=np.zeros((n,n))
Rg=np.zeros(n)
h=dl/(n-1.)
Ph=P*h/6
EJh=EJ/h
K0=EJh+2*Ph
K1=Ph-EJh
Kg[0][0]=1.
Kg[n-1][n-1]=1.
X=np.zeros(n)
X[n-1]=dl
for i in range (1,n-1):
    x=(i-0.5)*h            # середина i-го элемента
    Rg[i]=(M(x,g,s,dl,EJ,P)+M(x+h,g,s,dl,EJ,P))*h/2
    if i>1:
        Kg[i][i-1]=K1
    Kg[i][i]=2*K0
    if i<n-2:
        Kg[i][i+1]=K1
    X[i]=i*h
# Распечатка глобальной матрицы жёсткости и вектора нагрузок
print('Глобальная матрица жёсткости  Kg')
for i in range (0,n):
    for j in range (0,n):
        print('%8.3f'%Kg[i][j],end=' ')
    print('')
print('\nГлобальный вектор нагрузок  Rg')
for i in range (0,n):
    print('%8.3f'%Rg[i],end=' ')
Y=np.linalg.solve(Kg,Rg)
print('')
print('X')
for i in range (0,n):
    print('%8.3f'%X[i],end=' ')
print('')
print('\nВектор решения Y')
for i in range (0,n):
    print('%8.4f'%Y[i],end=' ')
print('')
plt.figure(figsize=(8,3))
plt.title('Вариант № %d    n= %d'%(s,n))
plt.xlabel('X')
plt.ylabel('Y')
plt.plot(X,-Y,'b-*')
plt.grid()
plt.show()
