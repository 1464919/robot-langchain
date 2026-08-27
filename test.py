# g = (x*x for x in range(3))   # 生成器表达式，也是生成器对象
# print(next(g))   # 0
# print(next(g))   # 1
# print(next(g))   # 4
# print(next(g))   # StopIteration
# def counter():
#     i = 0
#     while True:
#         yield i
#         i += 1
#
# c = counter()
# print(c)  # 0
# print(c)  # 1
# # 说明 i 的值在两次 yield 之间被记住了
try:
    num = int(input("请输入数字: "))
    result = int(100 / num)
    print(int(result),type(result))
except Exception as e:  # 捕获所有内置异常（不包括 KeyboardInterrupt、SystemExit 等）
        print(f"未知错误: {e}")
        # if num<100:
        #     raise ValueError("余额不足")
finally:
    print("执行完毕1")
print('next')
# def withdraw(balance, amount):
#     if amount > balance:
#         raise ValueError("余额不足")
#     return balance - amount
# print(withdraw(100,99))

