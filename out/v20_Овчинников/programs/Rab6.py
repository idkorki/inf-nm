# coding: utf-8
# Практическая работа №6. Задача линейного программирования
#   Z = s*x1 + g*x2 -> max
#   -x1/g - x2/s + 0.25 <= 0
#   -s*x1 + 2g*x2 - g*s <= 0
#   2s*x1 - g*x2 - g*s <= 0,   x1>=0, x2>=0
from scipy import optimize
import numpy as np
g=int(input('Введите g: '))
s=int(input('Введите s: '))
c=np.array([s,g])
print(' Исходный массив c')
print(c)
A_ub=np.array([[-1/g,-1/s],[-s,2*g],[2*s,-g]])
print(' Исходный массив A_ub')
print(A_ub)
B_ub=np.array([-0.25,g*s,g*s])
print(' Исходный массив B_ub')
print(B_ub)
res=optimize.linprog(-c,A_ub,B_ub)      # linprog ищет минимум, поэтому -c
print(res)
print('Zmax =',-res.fun,'  x1 =',round(res.x[0],4),'  x2 =',round(res.x[1],4))
