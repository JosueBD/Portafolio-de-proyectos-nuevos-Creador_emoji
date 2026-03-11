import reflex as rx
import os

class EmojiState(rx.State):
    mis_emojis: list[str] = []

    @rx.event
    async def subir_emoji(self, files: list[rx.UploadFile]):
        # Limpiamos la lista antes de subir uno nuevo para que no se acumulen
        self.mis_emojis = [] 
        
        for file in files:
            upload_data = await file.read()
            # En la nube es mejor usar la carpeta de uploads de Reflex
            outfile = os.path.join(rx.get_upload_dir(), file.filename)
            
            with open(outfile, "wb") as f:
                f.write(upload_data)
            
            # Usamos rx.get_upload_url para que la nube encuentre el archivo
            url = rx.get_upload_url(file.filename)
            self.mis_emojis.append(url)

    @rx.event
    def limpiar_todo(self):
        """Función para resetear la aplicación manualmente"""
        self.mis_emojis = []

    @rx.event
    def descargar_emoji(self, url: str):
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

            rx.flex(
                rx.foreach(
                    EmojiState.mis_emojis,
                    lambda img_url: rx.vstack(
                        rx.image(src=img_url, width="80px", height="auto", border_radius="md"),
                        rx.button(
                            "Bajar",
                            on_click=EmojiState.descargar_emoji(img_url),
                            size="1",
                            color_scheme="green",
                        ),
                        align="center",
                        spacing="2",
                    )
                ),
                wrap="wrap",
                justify="center",
                spacing="4",
            ),
            align="center",
            width="500px",
        ),
        padding_y="5em",
    )

app = rx.App()
app.add_page(index)