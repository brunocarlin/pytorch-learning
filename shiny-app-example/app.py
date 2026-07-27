import matplotlib.pyplot as plt
import numpy as np

from shiny import App, render, ui

app_ui = ui.page_fluid(
    ui.h2("Histogram Example"),
    ui.layout_sidebar(
        ui.sidebar(
            ui.input_slider(
                "n",
                "Number of bins",
                min=1,
                max=100,
                value=20,
            )
        ),
        ui.output_plot("histogram"),
    ),
)


def server(input, output, session):

    @output
    @render.plot
    def histogram():
        np.random.seed(12345)
        x = 100 + 15 * np.random.randn(500)

        fig, ax = plt.subplots(figsize=(8, 5))
        ax.hist(x, bins=input.n(), density=True)
        ax.set_title("Histogram")
        ax.set_xlabel("Value")
        ax.set_ylabel("Density")

        return fig


app = App(app_ui, server)