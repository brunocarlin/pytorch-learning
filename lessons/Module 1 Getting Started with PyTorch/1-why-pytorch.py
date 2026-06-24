# Adding Two Number with Pytorch

import torch

a = torch.tensor(2.0)
b = torch.tensor(3.0)

result = a + b
print(result)

print(result.type())


# it can be done with integers as well which is called as tensor of type long


a = torch.tensor(2)
b = torch.tensor(3)

result = a + b
print(result)

print(result.type())  # returns the type of the tensor 