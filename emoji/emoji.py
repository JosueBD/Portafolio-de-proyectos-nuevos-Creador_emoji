import reflex as rx
import os

class EmojiState(rx.State):
    mis_emojis: list[str] = []

    @rx.event
    async def subir_emoji(self, files: list[rx.UploadFile]):
        for file in files:
            upload_data = await file.read()
            
            # SOLUCIÓN DEFINITIVA: 
            # Usamos la carpeta 'assets' directamente para evitar el error de get_asset_path
            upload_dir = "assets"
            
            # Si por alguna razón la carpeta no existe, el código la crea automáticamente
            if not os.path.exists(upload_dir):
                os.makedirs(upload_dir)
                
            outfile = os.path.join(upload_dir, file.filename)
            
            with open(outfile, "wb") as f:
                f.write(upload_data)
            
            # Guardamos la ruta para que Reflex la muestre en el navegador
            if f"/{file.filename}" not in self.mis_emojis:
                self.mis_emojis.append(f"/{file.filename}")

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