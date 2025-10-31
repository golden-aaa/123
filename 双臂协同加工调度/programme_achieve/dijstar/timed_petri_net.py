import numpy as np

class TimedPetriNet:
    def __init__(self, pre_file, post_file, markings_file, delay_file,goal_file):
        self.pre = np.loadtxt(pre_file, dtype=int)
        self.post = np.loadtxt(post_file, dtype=int)
        self.markings = np.loadtxt(markings_file, dtype=int)
        self.delay = np.loadtxt(delay_file, dtype=int)
        self.goal = np.loadtxt(goal_file, dtype=int)
        
        self.waited_time = np.zeros(self.delay.shape, dtype=int)  
        self.total_time = 0  # 总的时间代价
        self.need_wait_time = 0  # 当前变迁需要等待的时间  
        
    def Enable(self,t):# 变迁使能规则
        return np.all(self.markings >= self.pre[:, t])
    
    def Get_Transition(self):# 记录能够激发的数据
        self.T = [t for t in range(self.pre.shape[1]) 
                       if self.Enable(t)]
        return self.T
    
    def Firing(self, t):  # 变迁规则
        if self.Enable(t):
            new_marking = self.markings + self.post[:, t] - self.pre[:, t]
            return new_marking
        return self.markings  
    
    def Need_Wait_Time(self, t, X): 
        required_delay = np.multiply(self.delay, self.pre[:, t])
        lambda_k = np.max(np.max(required_delay - X), 0)#还需要等待的时间（需要等待-已等待）防止小于0
        return lambda_k
        
    def Waited_Time(self, t, X, Y):
        self.need_wait_time = self.Need_Wait_Time(t,X)
        self.waited_time = (
            X- np.multiply(X, self.pre[:, t])
            + self.need_wait_time * np.maximum((Y - self.post[:, t]) , 0)
        )
        #已等待时间进行处理，已经激发的库所时间清零，如果库所还有token，则继续等待，
        self.waited_time = np.multiply(self.waited_time, self.delay > 0)#只考虑有延迟需要的

        return self.waited_time
    
    def Total_Time(self):
        self.total_time += self.need_wait_time
        return self.total_time

