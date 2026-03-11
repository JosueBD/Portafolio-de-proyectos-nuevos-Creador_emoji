import reflex as rx
import os

class EmojiState(rx.State):
    mis_emojis: list[str] = []

    @rx.event
    async def subir_emoji(self, files: list[rx.UploadFile]):
        self.mis_emojis = [] # Limpiamos antes de empezar
        for file in files:
            upload_data = await file.read()
            # Guardamos en la carpeta temporal de subidas de Reflex
            outfile = os.path.join(rx.get_upload_dir(), file.filename)
            
            with open(outfile, "wb") as f:
                f.write(upload_data)
            
            # ESTO ES CLAVE: Obtenemos la URL que Reflex sí puede servir
            url = rx.get_upload_url(file.filename)
            self.mis_emojis.append(url)

    @rx.event
    def limpiar_todo(self):
        self.mis_emojis = []

    @rx.event
    def descargar_emoji(self, url: str):
        # Forzamos la descarga desde la URL de subida
        return rx.download(url=url)

def index() -> rx.Component:
    return rx.center(
        rx.vstack(
            rx.heading("Creador de Emojis para la Comunidad", size="8"),
            
            rx.upload(
                rx.text("Suelta tu imagen aquí"),
                id="upload_final",
                border="2px dashed #3b82f6",
                padding="2em",
                border_radius="xl",
            ),
            
            rx.button(
                "Generar mi Emoji",
                on_click=EmojiState.subir_emoji(rx.upload_files(upload_id="upload_final")),
                color_scheme="blue",
                width="100%",
            ),

            rx.button(
                "Limpiar y empezar de nuevo",
                on_click=EmojiState.limpiar_todo,
                color_scheme="red",
                variant="outline",
                width="100%",
            ),   

            rx.divider(margin_y="2em"),

            rx.cond(
                EmojiState.mis_emojis.length() > 0,
                rx.flex(
                    rx.foreach(
                        EmojiState.mis_emojis,
                        lambda img_url: rx.vstack(
                            rx.image(src=img_url, width="200px", border_radius="md", shadow="lg"),
                            rx.button(
                                "Bajar Emoji",
                                on_click=EmojiState.descargar_emoji(img_url),
                                color_scheme="green",
                                margin_top="1em",
                            ),
                            align="center",
                        )
                    ),
                    padding_top="2em",
                    justify="center",
                ),
                rx.text("Esperando tu imagen...", color="gray", padding_top="2em")
            ),
            align="center",
            width="500px",
        ),
        padding_y="5em",
    )

app = rx.App()
app.add_page(index)