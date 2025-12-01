import streamlit as st

import numpy as np
import pandas as pd

class Entrada:

    def __init__(self, n: int, a: float, b: float, opcion_funcion: int):

        assert n > 0, "tamaño de muestra deber ser mayor a 0"

        self.n = n
        self.a = a
        self.b = b
        self.opcion_funcion = opcion_funcion

class Montecarlo(Entrada):

    def __init__(self, n: int, a: float, b: float, opcion_funcion: int, df: pd.DataFrame):

        super().__init__(n, a, b, opcion_funcion)

        self.df = df

    def funcion(self, x):

        if self.opcion_funcion == 1:
            return 1 / (np.exp(x) + np.exp(-x))
        elif self.opcion_funcion == 2:
            return 2 / (np.exp(x) + np.exp(-x))

    def estimar_integral(self):

        n, a, b = self.n, self.a, self.b

        df = pd.DataFrame(columns=["x_i", "f(x_i)", "(b-a)/n * f(x_i)", "2/pi * (b-a)/n * f(x_i)"])

        x = np.random.uniform(a, b, n)
        fx = self.funcion(x)
        integral_estimada = (2 / np.pi) * ((b - a) / n) * np.sum(fx)

        df["x_i"] = x
        df["f(x_i)"] = fx
        df["(b-a)/n * f(x_i)"] = ((b - a) / n) * fx
        df["2/pi * (b-a)/n * f(x_i)"] = (2 / np.pi) * ((b - a) / n) * fx

        self.df = df

        return df, integral_estimada

def main():

    st.set_page_config(page_title = "Montecarlo", layout = "wide")

    st.title("Montecarlo - Estimación Integral")

    st.sidebar.header("Parámetros")

    opcion_funcion = st.sidebar.selectbox(
        "selecciona función",
        (1, 2),
        format_func = lambda x: 
            "f(x) = 1 / (e^x + e^{-x})" if x == 1 else "f(x) = 2 / (e^x + e^{-x})"
    )
    n = st.sidebar.number_input("número réplicas (n)", min_value = 1, value = 100)
    a = st.sidebar.number_input("límite inferior (a)", value = -6.0)
    b = st.sidebar.number_input("límite superior (b)", value = 6.0)

    ejecutar = st.sidebar.button("ejecutar")
    descargar = st.sidebar.button("descargar CSV")

    if ejecutar:

        entrada = Entrada(n, a, b, opcion_funcion)
        montecarlo = Montecarlo(entrada.n, entrada.a, entrada.b, entrada.opcion_funcion, pd.DataFrame())

        df, integral_estimada = montecarlo.estimar_integral()

        st.subheader("resultados")
        
        st.write(df)

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("número replicas (n)", n)
        with col2:
            st.metric("limite inferior (a)", a)
        with col3:
            st.metric("limite superior (b)", b)
        with col4:
            st.metric("integral estimada (2/pi * (b-a)/n * sum(f(x_i)))", f"{integral_estimada:.6f}")

        st.session_state.df = df

    if descargar and hasattr(st.session_state, "df"):
        csv = st.session_state.df.to_csv(index = False)
        st.download_button("descargar CSV", csv, "resultados_montecarlo.csv")
    elif descargar:
        st.warning("primero ejecutar.")

if __name__ == "__main__":
    main()