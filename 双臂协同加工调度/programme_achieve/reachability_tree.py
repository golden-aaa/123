import numpy as np
import networkx as nx
from timed_petri_net import TimedPetriNet  # 导入赋时Petri网类
from graphviz import Digraph  # 用于绘制可达图

class TimedPetriNetReachabilityTree:
    def __init__(self, pre_file, post_file, markings_file, delay_file, goal_file):
        self.petri_net = TimedPetriNet(pre_file, post_file, markings_file, delay_file)
        self.goal_marking = tuple(np.loadtxt(goal_file, dtype=int))
        
        self.graph = nx.DiGraph()
        self.old_vertex = set()  
        self.new_vertex = [self.init_node()]  
        self.vertex_name = {}  
        self.next_vertex_id = 0  

    def init_node(self):
        m0 = tuple(self.petri_net.markings)
        v0 = tuple(np.zeros(self.petri_net.delay.shape, dtype=int))
        g0 = 0
        return (m0, v0, g0)

    def generate_vertex_name(self, node):
        marking, waited_time, total_time = node
        key = (marking, tuple(waited_time), total_time)
        if key not in self.vertex_name:
            vertex_name = f"X{self.next_vertex_id}"
            self.vertex_name[key] = vertex_name
            self.next_vertex_id += 1
        return self.vertex_name[key]

    def generate_reachability_graph(self):
        initial_marking = self.init_node()
        self.graph.add_node(initial_marking)#根节点
        while self.new_vertex:
            current_node = self.new_vertex.pop(0)
            current_marking, current_waited_time, current_total_time = current_node
            if current_node in self.old_vertex:
                continue
            if current_marking == self.goal_marking:
                continue

            # 标记当前节点为已探索
            self.old_vertex.add(current_node)
            self.petri_net.markings = np.array(current_marking)  # 恢复当前标识

            enabled_transitions = self.petri_net.Get_Transition()
            #enabled_transitions = [t for t in range(self.petri_net.pre.shape[1]) if self.petri_net.Enable(t)]

            for t in enabled_transitions:
                new_marking = self.petri_net.Firing(t)
                new_waited_time = np.minimum(self.petri_net.Waited_Time(t,current_waited_time,new_marking), self.petri_net.delay)   
                new_total_time = current_total_time + self.petri_net.Need_Wait_Time(t,current_waited_time)  

                new_node = (tuple(map(int, new_marking)), tuple(map(int, new_waited_time)), new_total_time)  
                is_new = True
                for old_node in self.old_vertex:
                    old_marking, old_waited_time, old_total_time = old_node
                    #GV:if old_marking == new_node[0] and old_waited_time >= new_node[1] and new_node[2] >= old_total_time:
                    if old_marking == new_node[0] and ((old_waited_time + (new_node[2] - old_total_time))  >= new_node[1]).all and   old_total_time <= new_node[2]:    
                        is_new = False
                        break
                    



                if is_new:
                    self.new_vertex.append(new_node)
                    self.graph.add_node(new_node)

                self.graph.add_edge(current_node, new_node, transition=t)

    def print_graph_data(self):
        print("顶点（标识，等待时间，总时间）：")
        for node in self.graph.nodes():
            marking, waited_time, total_time = node
            print(f'{self.generate_vertex_name(node)}: marking={tuple(map(int, marking))}, waited_time={tuple(map(int,waited_time))}, total_time={total_time}')

        # print("\n边（状态转移）：")
        # for src, dest, data in self.graph.edges(data=True):
        #     print(f"{self.generate_vertex_name(src)} --(t{data['transition']})--> {self.generate_vertex_name(dest)}")

    def draw_graph(self):
        dot = Digraph(comment='Reachability Graph')
        dot.attr(rankdir='TB')  

        for node in self.graph.nodes:
            vertex_name = self.generate_vertex_name(node)
            if node[0] == self.goal_marking:
                dot.node(vertex_name, label=f'{vertex_name}', shape='doublecircle', color='green')
            else:
                dot.node(vertex_name, label=f'{vertex_name}')
        dot.node("X0", shape="circle", color="red")  
        # 添加边
        for src, dest, data in self.graph.edges(data=True):
            dot.edge(self.generate_vertex_name(src), self.generate_vertex_name(dest), label=f't{data["transition"]}')

        dot.render('reachability_graph', format='png', view=True)

    def run(self):
        """运行整个生成和绘制可达图的过程"""
        self.generate_reachability_graph()
        self.print_graph_data()
        self.draw_graph()

reachability_graph = TimedPetriNetReachabilityTree('pre.txt', 'post.txt', 'markings.txt', 'delay.txt', 'goal.txt')
reachability_graph.run()