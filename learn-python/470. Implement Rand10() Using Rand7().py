# Given the API rand7() that generates a uniform random integer in the range [1, 7], write a function rand10() that generates a uniform random integer in the range [1, 10]. You can only call the API rand7(), and you shouldn't call any other API. Please do not use a language's built-in random API.

# Each test case will have one internal argument n, the number of times that your implemented function rand10() will be called while testing. Note that this is not an argument passed to rand10().

 

# Example 1:

# Input: n = 1
# Output: [2]
# Example 2:

# Input: n = 2
# Output: [2,8]
# Example 3:

# Input: n = 3
# Output: [3,8,10]
 

# Constraints:

# 1 <= n <= 105
 

# Follow up:

# What is the expected value for the number of calls to rand7() function?
# Could you minimize the number of calls to rand7()?
import random

def rand7():
    """
    :rtype: int
    """
    return random.randint(1, 7)


class Solution:
    def rand10(self):
        """
        :rtype: int
        """
        num = (rand7() - 1) * 7 + rand7()  # Generate a number in the range [1, 49]
        if num <= 40:
            return (num - 1) % 10 + 1  # Map to [1, 10]
        else:
            return self.rand10()  # Recurse if the number is greater than 40





class Solution:
    def rand10(self) -> int:
        while True:
            # Step 1: Standard 1-49 pool (uses 2 calls)
            a = rand7()
            b = rand7()
            num = (a - 1) * 7 + b
            if num <= 40:
                return (num - 1) % 10 + 1
            
            # Step 2: Recycle the 9 leftover numbers (41-49)
            # num - 40 gives a uniform range of [1, 9]
            num = (num - 40 - 1) * 7 + rand7() # New range: [1, 63] (uses 1 call)
            if num <= 60:
                return (num - 1) % 10 + 1
            
            # Step 3: Recycle the 3 leftover numbers (61-63)
            # num - 60 gives a uniform range of [1, 3]
            num = (num - 60 - 1) * 7 + rand7() # New range: [1, 21] (uses 1 call)
            if num <= 20:
                return (num - 1) % 10 + 1
                
            # If we hit 21 (only 1 outcome left), we finally give up and loop