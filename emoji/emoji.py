import reflex as rx
import os

class EmojiState(rx.State):
    # Usamos una lista de diccionarios para manejar nombre y URL
    fotos_subidas: list[dict[str, str]] = []

    @rx.event
    async def manejar_subida(self, files: list[rx.UploadFile]):
        for file in files:
            # 1. Leer los datos
            upload_data = await file.read()
            
            # 2. Guardar físicamente en el servidor
            upload_dir = rx.get_upload_dir()
            if not os.path.exists(upload_dir):
                os.makedirs(upload_dir)
            
            dest_path = os.path.join(upload_dir, file.filename)
            with open(dest_path, "wb") as f:
                f.write(upload_data)

            # 3. GENERAR URL PÚBLICA (El truco para la nube)
            # Esto evita que la imagen salga rota
            url_publica = rx.get_upload_url(file.filename)
            
            # Limpiamos y añadimos la nueva
            self.fotos_subidas = [{"name": file.filename, "url": url_publica}]

    @rx.event
    def limpiar(self):
        self.fotos_subidas = []

    def descargar(self, url: str):
        return rx.download(url=url)

def index() -> rx.Component:
    return rx.center(
        rx.vstack(
            rx.heading("Creador de Emojis", size="8", margin_bottom="1em"),
            
            # Zona de carga
            rx.upload(
                rx.vstack(
                    rx.button("Seleccionar Imagen", color_scheme="blue", variant="outline"),
                    rx.text("o arrastra y suelta aquí"),
                    align="center",
                    padding="2em",
                ),
                id="mi_upload",
                border="2px dashed #3b82f6",
                border_radius="xl",
                multiple=False,
                accept={"image/*": [".png", ".jpg", ".jpeg"]},
                on_drop=EmojiState.manejar_subida(rx.upload_files(upload_id="mi_upload")),
            ),

            rx.divider(margin_y="2em"),

            # Lógica Condicional: Solo muestra si hay fotos
            rx.cond(
                EmojiState.fotos_subidas.length() > 0,
                rx.vstack(
                    rx.foreach(
                        EmojiState.fotos_subidas,
                        lambda foto: rx.vstack(
                            rx.text("¡Emoji Listo!", font_weight="bold"),
                            rx.image(
                                src=foto["url"], 
                                width="250px", 
                                border_radius="15px",
                                shadow="2xl",
                                border="4px solid #3b82f6"
                            ),
                            rx.button(
                                "Descargar ahora",
                                on_click=lambda: EmojiState.descargar(foto["url"]),
                                color_scheme="green",
                                size="3",
                                width="100%",
                            ),
                            rx.button(
                                "Borrar y subir otra",
                                on_click=EmojiState.limpiar,
                                variant="ghost",
                                color_scheme="red",
                                size="1",
                            ),
                            spacing="4",
                        )
                    ),
                    align="center",
                ),
                # Si no hay fotos, mostramos un mensaje amigable
                rx.center(
                    rx.text("Esperando tu diseño...", color="gray", font_style="italic"),
                    height="200px",
                )
            ),
            align="center",
            width="100%",
            max_width="500px",
            padding="2em",
        ),
        width="100%",
    )

app = rx.App()
app.add_page(index)