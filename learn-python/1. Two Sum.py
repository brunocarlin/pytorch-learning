
class Solution:
    def twoSum(self, nums: List[int], target: int) -> List[int]:
        for i,value in enumerate(nums):
            no_value = nums.copy()
            no_value.pop(i)
            for j in no_value:
                result = value + j
                if result == target:
                    index_j = no_value.index(j) + 1
                    return i, index_j


Solution().twoSum([3,3], 6)



class Solution:
    def twoSum(self, nums: List[int], target: int) -> List[int]:
        seen={}
        for i in range(len(nums)):
            result=target-nums[i]
            if result in seen:
                return [seen[result],i]
            seen[nums[i]]=i

Solution().twoSum([2,4,5,7], 12)
