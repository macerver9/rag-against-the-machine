from src.indexing.python_parser import parse_python


content = '''# España, Málaga y programación €
# Comentario con ñ y á

def calcular_precio():
    mensaje = "España"
    return mensaje


class GestiónUsuarios:

    def obtener_usuario(self):
        return "José"
'''


blocks = parse_python(content)

for block in blocks:
    extracted = content[block.start:block.end]

    print(
        f"{block.type:10} "
        f"{block.name:20} "
        f"{block.start:5} "
        f"{block.end:5}"
    )
    print(extracted)
    print("-" * 40)