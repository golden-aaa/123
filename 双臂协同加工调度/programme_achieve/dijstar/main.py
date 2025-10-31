import time
from TimedPetriNetReachabilityTree import TimedPetriNetReachabilityTree
from a import TimedPetriNetReachabilityTree

def run():
    #E:\桌面\离散事件上课\赋时\matrix
    # 
    reachability_graph = TimedPetriNetReachabilityTree(
        'E:/桌面/离散事件上课/赋时/matrix/pre.txt', 
        'E:/桌面/离散事件上课/赋时/matrix/post.txt', 
        'E:/桌面/离散事件上课/赋时/matrix/markings.txt', 
        'E:/桌面/离散事件上课/赋时/matrix/delay.txt', 
        'E:/桌面/离散事件上课/赋时/matrix/goal.txt'
    )
    start_time = time.perf_counter()
    reachability_graph.generate_reachability_graph()
    end_time = time.perf_counter()

    reachability_graph.print_total_time()
    reachability_graph.get_new_node_count()

    print(f"代码总运行时间: {end_time - start_time:.4f} 秒")

if __name__ == '__main__':
    run()
