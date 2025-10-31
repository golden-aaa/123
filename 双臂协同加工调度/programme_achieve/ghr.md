# 赋时petri网
## 1.基本概念
1.赋时petri网在petri网的基础上引入时间的概念，其中${d_k}$表示第$k$个库所需要等待的时间,${v_k}$表示第$k$个库所已等待时间,${\lambda _k}$表示激发还需要等待的时间
2.赋时petri网的激发规则：
\[
\left\{
\begin{array}{l}
m_k \geq C^-(:, t_i), \quad t_i \in T \\
v_k \geq \text{diag}(d_k) * C^-(:, t_i)
\end{array}
\right.
\]

3.经过${\lambda _k}$时间后，系统更新：

\[
\left\{
\begin{array}{l}
m_{k + 1} = m_k + C(:, e_{k+1}) \\
\lambda_{k+1} = \max \{ \text{diag}(d_k) * C^-( :, t_i ) - v_k, 0 \} \\
v_{k + 1} = v_k - \text{diag}(v_k) * C^-( :, e_{k+1} ) + \lambda_{k+1} *  ( m_{k+1} - C^-( :, e_{k+1} ) )
\end{array}
\right.
\]



## 2.代码实现
``` python
import numpy as np
from scipy.sparse import csr_matrix
class TimedPetriNet:
    def __init__(self, pre_file, post_file, markings_file, delay_file):
        self.pre = np.loadtxt(pre_file, dtype=int)
        self.post = np.loadtxt(post_file, dtype=int)
        self.markings = np.loadtxt(markings_file, dtype=int)
        self.delay = np.loadtxt(delay_file, dtype=int)
        
        self.waited_time = np.zeros(self.delay.shape, dtype=int)  
        self.total_time = 0  # 总的时间代价
        self.need_wait_time = 0  # 当前变迁需要等待的时间  
        
    def Enable(self,t):# 变迁使能规则
        return np.all(self.markings >= self.pre[:, t])
    
    def Get_Transition(self):# 记录能够激发的数据
        self.T = [t for t in range(self.pre.shape[1]) 
                       if self.Enable(t)]
        return self.T
    
    def Firing(self, t):#变迁规则
        if self.Enable(t):            
            self.markings = self.markings + self.post[:, t] - self.pre[:, t]
        return self.markings
    
    def Need_Wait_Time(self, t, X): 
        required_delay = np.multiply(self.delay, self.pre[:, t])
        lambda_k = max(np.max(required_delay - X), 0)#还需要等待的时间（需要等待-已等待）防止小于0
        return lambda_k
        
    def Waited_Time(self, t):
        self.need_wait_time = self.Need_Wait_Time(t,self.waited_time)
        self.waited_time = (
            self.waited_time- np.multiply(self.waited_time, self.pre[:, t])
            + self.need_wait_time * (self.markings - self.post[:, t])
        )
        #已等待时间进行处理，已经激发的库所时间清零，如果库所还有token，则继续等待，
        self.waited_time = np.multiply(self.waited_time, self.delay > 0)#只考虑有延迟需要的

        return self.waited_time
    
    def Total_Time(self):
        self.total_time += self.need_wait_time
        return self.total_time
        
    def run(self,steps):
        print("初始标识：", self.markings)
        for _ in range(steps):
            self.T = self.Get_Transition()
            if self.T:
                tran = np.random.choice(self.T)
            else:
                print("\n无法发生变迁")
                break
            self.Firing(tran)  
            self.Waited_Time(tran)
            self.Total_Time()
            print("\n可激发变迁: ", self.T)
            print("激发变迁：", tran)
            print("当前标识：", self.markings)
            print("token已等待时间: ", self.waited_time)
            print("总耗时", self.total_time)  
                       
            
timed_petri_net = TimedPetriNet('pre.txt', 'post.txt', 'markings.txt', 'delay.txt')
timed_petri_net.run(10)
    
```