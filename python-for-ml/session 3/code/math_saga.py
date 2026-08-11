def factorial(num: int):
    '''
    calculate n! using recursion

    parameters
    ----------------------------
    num : int

    return
    ----------------------------
    int
    '''

    if num < 0:
        raise ValueError("Factorial is undefined for negative value")

    if num == 0 or num == 1:
        return 1

    return num * factorial(num - 1)





def is_prime(num: int) -> bool:
    """
    Checks whether a number is prime.

    Args:
        num (int): The number to check.

    Returns:
        bool: True if the number is prime, otherwise False.
    """

    for i in range(2, num):
        if num % i == 0:
            return False

    return True







def common_divisors(num1: int, num2: int) -> list[int]:
    limit = min(num1, num2)
    divisors = []

    for divisor in range(1, limit + 1):
        if num1 % divisor == 0 and num2 % divisor == 0:
            divisors.append(divisor)

    return divisors



