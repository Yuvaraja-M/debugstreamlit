import ast

# source_code = """
# def process_payment(amount):
#     response = requests.post(payment_url, timeout=2)
#     return response

# def refund_payment(payment_id):
#     return payment_id
# """

def extract_functions(source_code: str):
    tree = ast.parse(source_code)

    chunks = []
    def visit_node(node,class_name=None, parent_function=None):
        if isinstance(node, ast.ClassDef):
            class_name = node.name
        next_parent = parent_function

        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            next_parent = node.name             
        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
            chunks.append({
                "function_name":node.name,
                "class_name": class_name,
                "function_type": (
                    "method" if class_name else "function"
                ),
                "start_line": node.lineno,
                "end_line": node.end_lineno,
                "content": ast.get_source_segment(
                    source_code, node
                )                
            })
        for child in ast.iter_child_nodes(node):
            visit_node(child, class_name, next_parent)
    visit_node(tree)

    return chunks

if __name__ == "__main__":
    source_code = """
    class PaymentService:
        def process_payment(self, amount):
            return amount > 0

    def health_check():
        return "OK"
    """

    chunks = extract_functions(source_code)

    for chunk in chunks:
        print(chunk["function_name"], chunk["class_name"],
            chunk["function_type"])