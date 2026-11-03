'''
不同的排序方式的差异
1、list.sort
2、sorted
list.sort 方法会就地排序列表，也就是说不会把原列表复制一份。这也是这个方法的
返回值是 None 的原因，提醒你本方法不会新建一个列表。在这种情况下返回 None 其实
是 Python 的一个惯例：如果一个函数或者方法对对象进行的是就地改动，那它就应该返
回 None，好让调用者知道传入的参数发生了变动，而且并未产生新的对象。
'''

'''
参数：
reverse：是否倒序
key：比较函数，返回number type 方便比较
'''

'''
用bisect来管理已排序的序列
1、bisect
2、insort
两个函数都利用二分查找算法来在有序序列中查找或插入元素
曾经听说过数量少于255的话，直接排序也很快，不用二分查找的。
但是这是python脚本形式的，估计指令执行就不同了，要timeit来测试一下。
'''
a= list(range(0,10))
print(id(a),a) #id是对象检查的思路，等同于c++中取地址的行为吧。
a.sort(reverse=True)# overwrite self
print(id(a),a) 
fruits = ['grape', 'raspberry', 'apple', 'banana']
print(sorted(fruits)) #create new 
print( fruits ) # keep old
print(sorted(fruits,reverse=True)) #create new 
print(sorted(fruits,key=len,reverse=True)) #create new 
# 自定义的key，默认是lambda/func
print(sorted(fruits,key=lambda x:x[0],reverse=True)) #create new 
# 使用tuple形式来逐次比较
words = ["apple", "bat",'but', "cat", "at", "banana", "a",'bit']

words.sort(key=lambda s: (s[0], len(s)))#最简lambda形式，不用写return，用tuple形式表示可以，
#在其他语言中等于->c#
print(words)
merged = list(set(words+ fruits))
# 先首字母拍，第二就是长度，第三个就是整体排序
print(words.sort(key=lambda s: (s[0].lower(), len(s), s.lower())))
# 这里再花一点就是，我希望，第三个是reverse的，我的写法就有了
# 分多次sort，显然很慢了吧。
words = ["bat", "bit", "but", "apple", "banana", "a", "cat", "at"]
# 目标：首字母升序，长度升序，第三项（字符串本身）降序，当然数字就取负值就好了。不用这么写。
# 想得好，写得差。
words.sort(key=lambda s: s, reverse=True)  # 先按第三项降序
words.sort(key=lambda s: len(s))           # 再按长度升序
words.sort(key=lambda s: s[0])             # 最后按首字母升序
print(words)

# 还有一种就是用functiontools 自己写个cmp函数
# 灵活但是代码多，应该速度更快？毕竟一次就排好了嘛
# 但是还是上面的排序最问题，嗯，排序也有稳定性的问题的。
from  functools import cmp_to_key
def cmp(a,b):
    # 第一项：首字母升序
    if a[0]!= b[0]:
        return -1 if a[0]<b[0] else 1
    # 第二项：长度升序
    if len(a)!=len(b):
        return -1 if len(a)<len(b) else 1
    # 第三项：字符串降序
    if a!=b:
        return -1 if a>b else 1
    return 0

words = ["bat", "bit", "but", "apple", "banana", "a", "cat", "at"]
words.sort( key=cmp_to_key(cmp))
print(words)  

# 排序是查找的基础。
# 标准库的bisect模块给我们提供了二分查找算法。
# bisect 模块包含两个主要函数，bisect 和 insort，两个函数都利用二分查找算法来在
# 有序序列中查找或插入元素。
# bisect(stack, filter)->int 查找位置
# stack.insert(index,element) 插入新值
# 用insort 一步到位，减少脚本消耗，速度较快。
import bisect
HAYSTACK = [1, 4, 5, 6, 8, 12, 15, 20, 21, 23, 23, 26, 29, 30]
NEEDLES = [0, 1, 2, 5, 8, 10, 22, 23, 29, 30, 31]
ROW_FMT = '{0:2d} @ {1:2d}    {2}{0:<2d}'
# bisect默认会返回最终的位置，但是不至于返回负值的。所以offset结果是对的。
def injectSortedSeqPositionShow( fn, seq, elements ):
    for e in elements:
        position = fn( seq, e )
        offset = position * '  |'
        print(ROW_FMT.format(e, position, offset))

# 插入要倒着插入，否则会怎么样呢？
# left是指最后的插入位置，一般就是在后面，序列的right吧
bisect_fn = bisect.bisect_left
print('DEMO:', bisect_fn.__name__)
print('haystack ->', ' '.join('%2d' % n for n in HAYSTACK))
injectSortedSeqPositionShow(bisect_fn,HAYSTACK,NEEDLES)

bisect_fn = bisect.bisect
print('DEMO:', bisect_fn.__name__)
print('haystack ->', ' '.join('%2d' % n for n in HAYSTACK))
injectSortedSeqPositionShow(bisect_fn,HAYSTACK,NEEDLES)

# keep seq ordered 就很重要了，所以就要insort，就是都可能要插入的。
# 过去一般都说倒序的插入，但是看用例里面没有这样处理，先把官方例子放出来看看。
import random
SIZE = 7
random.seed( 2026093000 )#date
my_list = []
for i in range( SIZE ):
    new_item = random.randrange(SIZE*2)# 在这个范围内获得一个随机数
    bisect.insort(my_list, new_item)#查找插入list中
    print('%2d ->' % new_item, my_list)#对拍结果

# 我又手痒了，写个linq template的形式吧
print('Linq Accumulate:')
from itertools import accumulate
random.seed( 2026093001 )#date
for _ in accumulate(
    (random.randrange(SIZE*2) for _ in range(SIZE)),
    lambda acc, x:bisect.insort(acc, x) or print('%2d ->' % x, acc) or acc,
    initial=[]
):
    pass
# 上面用list 框起来也能执行。还有特殊的用法，不用写or，包成tuple,顺便改成插入到left
print('New Linq Accumulate:')
random.seed( 2026093003 )#date
for _ in accumulate(
    (random.randrange(SIZE*2) for _ in range(SIZE)),
    lambda acc, x:(bisect.insort_left(acc, x) , print('%2d ->' % x, acc) , acc)[-1],
    initial=[]
):
    pass