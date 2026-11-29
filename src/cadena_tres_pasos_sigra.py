"""Bloque 18. Propuesta para practicar tres pasos dependientes con SIGRA."""
import os
from dotenv import load_dotenv
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser


def construir_cadena(modelo):
    """Construyo la cadena y recibo el modelo para poder probarla sin API."""
    # Primero identifico los datos matemáticos y la dificultad del mensaje.
    identificar = PromptTemplate.from_template(
        "Analiza este mensaje para SIGRA. Identifica el concepto matemático, "
        "los datos y la dificultad expresada. No inventes antecedentes del estudiante. "
        "Conserva los datos necesarios para elaborar una pista:\n{texto}"
    ) | modelo | StrOutputParser()
    # Después uso ese análisis para redactar una ayuda breve.
    orientar = PromptTemplate.from_template(
        "A partir de este análisis, redacta una pista matemática concreta y breve. "
        "No des la solución final ni emitas diagnósticos:\n{analisis}"
    ) | modelo | StrOutputParser()
    # Finalmente ordeno la ayuda sin agregar contenidos que no aparezcan en ella.
    presentar = PromptTemplate.from_template(
        "Presenta esta ayuda de SIGRA como dos viñetas: una pista y una pregunta "
        "para que el estudiante continúe. Conserva su significado:\n{ayuda}"
    ) | modelo | StrOutputParser()
    return (
        identificar
        | (lambda analisis: {"analisis": analisis})
        | orientar
        | (lambda ayuda: {"ayuda": ayuda})
        | presentar
    )


if __name__ == "__main__":
    from langchain_google_genai import ChatGoogleGenerativeAI
    load_dotenv()
    # Uso la configuración de mi agente actual; debo comprobar acceso a ese modelo.
    modelo = ChatGoogleGenerativeAI(
        model=os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite"), temperature=0
    )
    cadena = construir_cadena(modelo)
    print(cadena.invoke({"texto":
        "Estoy en quinto básico. Al sumar 1/2 + 1/4 obtuve 2/6 "
        "porque sumé los numeradores y los denominadores. ¿Cómo puedo revisar mi paso?"
    }))
