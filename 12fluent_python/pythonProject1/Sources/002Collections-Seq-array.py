'''
替代List的理由
1、效率高
2、内存占用少，这里用memoryview，我也用过sys.getsizeof的形式
基本上跟程序设计的性能测试的两个方面是相同的。
'''
from datetime import date
from random import *
import array
import tracemalloc
import time
import sys
seed(int(date.today().strftime('%Y%m%d')))
N = 10**7
def bench( label, factory ):
    tracemalloc.start()
    t0= time.perf_counter()
    obj = factory()
    dt = time.perf_counter() - t0
    cur, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f'{label:16}  {dt:.3f}s  '
          f'getsizeof={sys.getsizeof(obj)/1024**2:.1f}MiB  '# 不用timeit主要还是内存检查
          f'peak={peak/1024**2:.1f}MiB')
    return obj
bench('array.array d', lambda: array.array('d', (random() for _ in range(N))))
bench('list',          lambda: [random() for _ in range(N)])


'''
使用NumPy和SciPy是必须的
用array就用他们吧，可以方便改维度的。
'''
'''
数据结构中的各种队列
deque 双向队列
queue 队列
multiprocessing下的Queue，任务管理下的队列
asyncio下的Queue、LifoQueue、PriorityQueue和JoinableQueue
heapq：堆队列
'''