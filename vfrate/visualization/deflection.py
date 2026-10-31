import numpy as np
import scipy.special

class BaseGlottisDeflection:
    
    def __init__(self, phase_right=0, phase_left=0.5):
        self.phase_right = phase_right
        self.phase_left = phase_left

    def get_deflection(self, t: float) -> float:
        """
        Animated opening/deflection of the vocal folds to the midline
        """
        
        return np.cos(2*np.pi*t)

    def get_left_deflection(self, t, phase):
        return self.get_deflection(t + phase)
    
    def get_right_deflection(self, t, phase):
        return self.get_deflection(t + phase)
    
    def __call__(self, t, minimal_gap=0):

        right_deflection = self.get_right_deflection(t, self.phase_right)
        left_deflection = self.get_left_deflection(t, self.phase_left)

        c = minimal_gap / 2

        if right_deflection + c < left_deflection - c:
            r = right_deflection
            l = left_deflection
        else:
            mean = (left_deflection + right_deflection)/2
            r = mean - c
            l = mean + c

        return (r, l)


class ClosureGlottisDeflection(BaseGlottisDeflection):

    def __init__(self):
        super().__init__()

        self.closure: float = 0
    
    def get_left_deflection(self, t, phase):
        if self.closure == -1:
            return t*0

        return (super().get_left_deflection(t, phase)+self.closure) / (1 + self.closure)
    
    def get_right_deflection(self, t, phase):
        if self.closure == -1:
            return t*0
        
        return (super().get_right_deflection(t, phase)-self.closure) / (1 + self.closure)
    

class PhaseGlottisDeflection(BaseGlottisDeflection):
    
    def __init__(self):
        super().__init__()

        # sine amplitude is slightly decreased for "in-phase" motion 
        self.amplitude_decay: float = 0.3
    
    def get_left_deflection(self, t, phase):
        
        delta_phase = self.phase_right - self.phase_left
        c = self.amplitude_decay*(1-2*delta_phase)

        return (self.get_deflection(t + phase) + c)/(1+c)
    
    def get_right_deflection(self, t, phase):
        
        delta_phase = self.phase_right - self.phase_left
        c = self.amplitude_decay*(1-2*delta_phase)

        return (self.get_deflection(t + phase) - c)/(1+c)


class FactorialDampedCosineSeries:
    """
    Implements a factorially damped fourier series

    sum(a^i/i! * cos(b^i*t)) / sum(a^i/i!)
    """
    
    def __init__(self, n=100):
        self._factorials = np.array([scipy.special.factorial(i, exact=False) for i in range(n+1)])

    def __call__(self, t, a, b):
        factors = a**np.arange(len(self._factorials)) / self._factorials

        return sum(c*np.cos(t * b**i) for i, c in enumerate(factors)) / np.sum(factors)


class RegularityGlottisDeflection(BaseGlottisDeflection):

    def __init__(self):
        super().__init__()

        self.regularity: float = 1
        self.harmonic_base: float = 1.3

        self._function = FactorialDampedCosineSeries(10)
    
    def get_deflection(self, t):
        """
        Animated opening/deflection of the vocal folds to the midline
        """

        return self._function(np.pi*2*t, 1-self.regularity, self.harmonic_base)
    