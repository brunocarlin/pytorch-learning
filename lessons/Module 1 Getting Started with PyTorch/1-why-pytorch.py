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

# You can also create multi-dimensional tensors (e.g., matrices)
# This is useful for handling batches of data or images.
matrix_a = torch.tensor([[1.0, 2.0], [3.0, 4.0]])
matrix_b = torch.tensor([[5.0, 6.0], [7.0, 8.0]])

result_matrix = matrix_a + matrix_b
print(result_matrix)
print(result_matrix.shape)  # Returns the dimensions of the tensor (e.g., torch.Size([2, 2])) 

