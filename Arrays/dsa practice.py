def func(array):
    a=len(array)
    b=[]
    for i in range(a):
        for j in range(i+1,a):
            if array[i]==array[j]:
                b.append([array[i],array[j]])
    print(b)
func([1,2,3,5,5,9,8,7,6,6,5,6,7,8,])

