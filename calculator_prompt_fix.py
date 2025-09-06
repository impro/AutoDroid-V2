#!/usr/bin/env python3
"""
Calculator-specific prompt improvement for AutoDroid
Enhances action generation for calculator operations
"""

def improve_calculator_prompt(original_prompt, task):
    """
    Add calculator-specific guidance to the prompt
    """
    
    # Check if this is a calculator task
    calc_keywords = ['calculate', 'calculator', '+', '-', '*', '/', '=', 'add', 'subtract', 'multiply', 'divide']
    is_calc_task = any(keyword in task.lower() for keyword in calc_keywords)
    
    if not is_calc_task:
        return original_prompt
    
    # Add calculator-specific instructions
    calculator_guidance = """

**IMPORTANT for Calculator tasks**:
When performing calculations, you need to:
1. First tap on each digit of the first number individually
2. Then tap the operation button (+, -, ×, ÷)  
3. Then tap on each digit of the second number individually
4. Finally tap the equals (=) button to get the result

For example, to calculate "123 + 456":
- Tap button with text "1"
- Tap button with text "2"
- Tap button with text "3"
- Tap button with text "+"
- Tap button with text "4"
- Tap button with text "5"
- Tap button with text "6"
- Tap button with text "="

Look for buttons with single digits (0-9) and operation symbols (+, -, ×, ÷, =) in the UI.
"""
    
    # Insert before the request prompt
    if "Your answer should always use the following format:" in original_prompt:
        parts = original_prompt.split("Your answer should always use the following format:")
        return parts[0] + calculator_guidance + "\nYour answer should always use the following format:" + parts[1]
    else:
        return original_prompt + calculator_guidance

def extract_calculation_steps(task):
    """
    Extract the numbers and operation from a calculation task
    """
    import re
    
    # Pattern to match calculations like "123 + 456"
    pattern = r'(\d+)\s*([+\-*/])\s*(\d+)'
    match = re.search(pattern, task)
    
    if match:
        num1, op, num2 = match.groups()
        
        # Convert operation symbols
        op_map = {'+': '+', '-': '-', '*': '×', '/': '÷'}
        op_symbol = op_map.get(op, op)
        
        steps = []
        # Add steps for first number
        for digit in num1:
            steps.append(f"tap button '{digit}'")
        # Add operation
        steps.append(f"tap button '{op_symbol}'")
        # Add steps for second number  
        for digit in num2:
            steps.append(f"tap button '{digit}'")
        # Add equals
        steps.append("tap button '='")
        
        return steps
    
    return []

if __name__ == "__main__":
    # Test the function
    test_task = "Open Simple Calculator and calculate 123 + 456"
    steps = extract_calculation_steps(test_task)
    print("Calculation steps:")
    for i, step in enumerate(steps, 1):
        print(f"  {i}. {step}")