"""
slicing 切片一般就是对Range和index的使用。
切片就提供一些特好有易读的语句。
1、当只有最后一个位置信息时，我们也可以快速看出切片和区间里有几个元
2、当起止位置信息都可见时，我们可以快速计算出切片和区间的长度，用后一个数减去
第一个下标（stop - start）即可。
3、这样做也让我们可以利用任意一个下标来把序列分割成不重叠的两部分，只要写成
my_list[:x] 和 my_list[x:] 就可以了--这一点确实是写算法中最好的一块啊
4、，我们还可以用 s[a:b:c] 的形式对 s 在 a 和 b 之间以 c 为间隔
取值。c 的值还可以为负，负值意味着反向取值。a:b:c 这种用法只能作为索引或者下标用在 [] 
中来返回一个切片对象：slice(a, b,c)
"""
l = [10, 20, 30, 40, 50, 60]
print( l[:2] ) # 到2，但不包括2
print(l[2:])# 从2开始到尾
# 体现出python的设计很精妙啊，刚好凑整体了，都不用特别计算
print(l[:2]+l[2:])
# 计算长度也很方便，不用写成end-start+1，去掉了后面的加1
print(len(l[:2]))
# 正着数或者倒着数都可以
print( l[:-2] )
print(l[-2:])
print(l[:-2]+l[-2:])
# 使用a:b:c 来处理，每个参数都有默认值，a默认为0，b默认为len(s)+1，c默认为1

# 对对象进行切片
s = 'bicycle'
print(s[1::])
print(s[::-1])
# 下面三个等价，但是要明白它们的含义
print(s[::])
print(s[-len(s)::])
print(s[:len(s)+1:])
# 这里要看看那个经典基础算法，找sortedlist中重复数量

# 定义slice，在c#里面也有类似的，好像叫indexer？
#纯文本文件形式的收据以一行字符串的形式被解析
invoice = """
... 0.....6................................40........52...55........
... 1909  Pimoroni PiBrella                    $17.50    3    $52.50
... 1489  6mm Tactile Switch x20                $4.95    2     $9.90
... 1510  Panavise Jr. - PV-201                $28.00    1    $28.00
... 1601  PiTFT Mini Kit 320x240               $34.95    1    $34.95
... """
# slice 要多注意,感觉是对Range进行切片，但是有点怪怪的。
# slice 应该跟 c#的Index Struct差不多，就是可以反复用
# 不用反复直接内置到代码里面。确定就是确定边界啥的。
SKU = slice(0,6)#这样去检查反倒是错的
DESCRIPTION = slice(6, 40)# 是对的
UNIT_PRICE = slice(40, 55)# 是对的 
ITEM_TOTAL = slice(55, 59)# 是对的
MONEY_TOTAL= slice(59,None)# 对了，指向末尾
line_items = invoice.split('\n')[2:]
for item in line_items:
    item = item[3:]
    print(item[SKU], item[MONEY_TOTAL])
# 感觉这么写才好一点
[print(line[SKU], line[MONEY_TOTAL]) 
    for item in line_items 
        if(line:=item[3:]) !=None]
## slice 可以赋值，但是赋值对下也是一个range？
import sys 
#list 里存的不是 int 对象本体，是指向 int 对象的指针（64 位平台 = 8 字节）
print('='*5)
a = list(range(10)) # 0~9
print(sys.getsizeof([]))            # 头部
print(sys.getsizeof(a))             # 136
print(sys.getsizeof(a) - sys.getsizeof([]))   # 80
print((sys.getsizeof(a) - sys.getsizeof([])) // 8)  # 10 = 元素个数
print(sum(map(sys.getsizeof, a)))   # 280 = int 对象总和，不含在 getsizeof(a) 里
print('='*5)


print(a,len(a),sys.getsizeof(a))
#slice for setting,同时还多则增加，少则减少
a[2:5]=[20,30]
# getsizeof(a) 在减少的时候，并不一定会改内存。
# 下面三项都是这样的，
print(a,len(a),sys.getsizeof(a))
a[5:]=[]
print(a,len(a),sys.getsizeof(a))
# del slice,不会实际减少内存的。
del a[5:]
print(a,len(a),sys.getsizeof(a))


# 对序列使用+和* 就是数学operator， 从数学角度是 +：增加，* 表示倍乘,类似instances的形式
# 对应的底层代码是 __iadd__ 对应+= ，__imul__ 对应*= ，都有退回的操作（去掉i的函数就行了）
# 用id来判断对象型语法的对象关系，是否指向同一个对下。
print('list add mul operator')
a = list(range(1,4))#list 有自己带的头部信息的，再加上预留内存等，另外list默认存object
print(a,id(a),len(a),sys.getsizeof(a))
a += [12,13,14] # 扩大 长度和内存占用并不匹配的，动态分配的设计。
print(a,id(a),len(a),sys.getsizeof(a))
a *= 2
print(a,id(a),len(a),sys.getsizeof(a))
# 对比一下这种情况
board = [['_'] * 3 for i in range(3)]
print(board,id(board),len(board),sys.getsizeof(board))
board[1][2] = 'X'
print(board,id(board),len(board),sys.getsizeof(board))
# 引用的对下
b = ['_'] * 3
board = [ b  for i in range(3)]
print(board,id(board),len(board),sys.getsizeof(board))
board[1][2] = 'X' # board[1] 指一个引用 后面的index 指定引用下index进行修改
b[0]='a'# 直接向引用对下进行修改也行。
print(board,id(board),len(board),sys.getsizeof(board))
#上面这种用法其实非常的好，一级表示表示列，对应具体的index，就指明x,y 

# 下面这种就是python的特殊形式 
print('另外一种使用形式：少量变量')
weird_board = [['_'] * 3] * 3
print(weird_board,id(weird_board),len(weird_board),sys.getsizeof(weird_board))
weird_board[1][2] = 'O' #单一instance的形式
print(weird_board,id(weird_board),len(weird_board),sys.getsizeof(weird_board))
weird_board[0]=['X','_','O']# 更改了第一个instance，替代，引用关系变化了
print(weird_board,id(weird_board),len(weird_board),sys.getsizeof(weird_board))
# 【其实上面的写法还要多层分析，我希望的是 能够走统一设置的思路】
#【比如二维的数组，A[i,j]=a, 就确定的指出，对应确定的位置上设置了a】
# 【A[i,None]=a,就是第i 行，每个元素都设置了a，如果简写就是A[i]=[a]*len[A[a]]】
# 【如果要把第i列都设置成a，就写成A[None,i]=a 】



# [多维array的分配形式总是复杂的，参考c#下的，表示形式都不一样]
# 不可变的tuple 也支持 += *= 每次会变换一次id
a = tuple(range(5))
b = a
a *= 2
c = d = a
c += (50,80) # tuple += list 已经报错了。
print(id(b),id(a),id(d),c) # 变化了
# 因为list是混合类型的，所以+= 就有变化了

# 在不可变的tuple里面塞个对象，然后修改对象的情况
# 不可变的tuple变得可变了，破坏了语法含义。
print('可变的list 放在不可变的tuple里面的结果')
a = [12,13]
b =(1,2,3,a)
print( id(a),id(b) )
a += [20,30,50,100]
# 确实就变化了，可以认为tuple里面引用了对象a，a的更新会显示在b的打印内容汇总
b += (20,30,50,100)
print( id(a),id(b) )# b的id变了，说明tuple本身是不可变的。






