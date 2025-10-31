from collections import defaultdict
import numpy as np
import heapq
from timed_petri_net import TimedPetriNet  # 导入赋时Petri网类

class TimedPetriNetReachabilityTree:
    def __init__(self, pre_file, post_file, markings_file, delay_file, goal_file):
        self.petri_net = TimedPetriNet(pre_file, post_file, markings_file, delay_file, goal_file)
        
        self.graph = defaultdict(dict)  
        self.old_vertex = {} 
        self.new_vertex = []  
        self.next_vertex_id = 0  
        self.total_time_to_goal = None
        self.new_node_count = 0
        heapq.heappush(self.new_vertex, (0, self.init_node()))  # 小顶堆

    def init_node(self):
        m0 = tuple(map(int, self.petri_net.markings))
        v0 = tuple(map(int, np.zeros(self.petri_net.delay.shape)))
        g0 = 0
        return (m0, v0, g0)

    def generate_reachability_graph(self):
        
        while self.new_vertex:
            current_total_time, current_node = heapq.heappop(self.new_vertex)
            current_marking, current_waited_time, _ = current_node
            
            if current_marking == tuple(map(int, self.petri_net.goal)):
                self.total_time_to_goal = current_total_time
                break

            node_key = tuple(current_marking)
            if node_key in self.old_vertex and (self.old_vertex[node_key][0] == current_waited_time).all() and self.old_vertex[node_key][1] <= current_total_time:
                continue

            self.old_vertex[node_key] = (np.array(current_waited_time), current_total_time)
            self.petri_net.markings = np.array(current_marking)

            enabled_transitions = self.petri_net.Get_Transition()
            for t in enabled_transitions:
                new_marking = self.petri_net.Firing(t)
                new_waited_time = np.minimum(self.petri_net.Waited_Time(t, current_waited_time, new_marking), self.petri_net.delay)
                new_total_time = current_total_time + self.petri_net.Need_Wait_Time(t, current_waited_time)
                new_node_key = tuple(new_marking)             

                is_new = True
                if new_node_key in self.old_vertex:
                    old_waited_time, old_total_time = self.old_vertex[new_node_key]
                    if (np.array(old_waited_time) + (new_total_time - old_total_time) >= np.array(new_waited_time)).all() and old_total_time <= new_total_time:
                        is_new = False
                
                if is_new:
                    new_node = (tuple(map(int, new_marking)), tuple(map(int, new_waited_time)), new_total_time)
                    heapq.heappush(self.new_vertex, (new_total_time, new_node))
                    
                    self.graph[current_node][new_node] = {'transition': t}
                    
                    self.new_node_count += 1

    def print_total_time(self):
        print(f"到达目标状态需要的总时间：{self.total_time_to_goal}")
        
    def get_new_node_count(self):
        print(f"搜索过程中进入到 new 节点的数量: {self.new_node_count}")

    def get_total_time(self):
        return self.total_time_to_goal
