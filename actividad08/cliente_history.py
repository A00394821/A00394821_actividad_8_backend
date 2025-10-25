#!/usr/bin/env python3
"""
Cliente de prueba para el endpoint /api/v1/history
Utiliza Rich para mostrar resultados de manera visual y clara

Estudiante: A00394821
"""

import os
import argparse
import requests
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.json import JSON
from rich.table import Table
from rich import print as rprint

# Load environment variables from .env file
load_dotenv()

# Initialize Rich console
console = Console()

# Student ID - usado en todas las operaciones
STUDENT_ID = "A00394821"


def get_firebase_token(base_url, user_id="test-user-cliente"):
    """
    Genera un token de autenticación de Firebase automáticamente

    Args:
        base_url: URL base de la API
        user_id: ID del usuario para el token

    Returns:
        str: Token de autenticación o None si falla
    """
    try:
        response = requests.post(
            f"{base_url}/auth/token",
            json={"user_id": user_id},
            headers={"Content-Type": "application/json"}
        )
        if response.status_code == 200:
            return response.json()["token"]
    except Exception as e:
        console.print(f"[red]Error generando token: {e}[/red]")
    return None


def get_auth_headers(base_url):
    """
    Obtiene los headers de autenticación necesarios

    Args:
        base_url: URL base de la API

    Returns:
        dict: Headers HTTP con autenticación si está disponible
    """
    token = os.getenv("ID_TOKEN", "") or get_firebase_token(base_url)
    headers = {"Content-Type": "application/json"}

    if token:
        headers["Authorization"] = f"Bearer {token}"
        console.print("[green]✓[/green] Usando autenticación con token")

    return headers


def list_history(base_url, headers):
    """
    GET /api/v1/history - Lista el historial de traducciones
    Filtra por userId y limita los resultados

    Args:
        base_url: URL base de la API
        headers: Headers HTTP para la petición
    """
    console.print("\n" + "="*70)
    console.print(Panel.fit(
        f"[bold cyan]GET - Listar Historial[/bold cyan]\n"
        f"Filtrando por userId: [bold yellow]{STUDENT_ID}[/bold yellow]",
        border_style="cyan"
    ))

    # Realizar petición GET con filtros
    url = f"{base_url}/history?userId={STUDENT_ID}&limit=10"
    console.print(f"[dim]URL: {url}[/dim]")

    response = requests.get(url, headers=headers)

    # Mostrar código de estado
    status_color = "green" if response.status_code == 200 else "red"
    console.print(f"\n[{status_color}]Status Code: {response.status_code}[/{status_color}]")

    # Mostrar respuesta
    if response.status_code == 200:
        data = response.json()
        items = data.get("items", [])

        console.print(f"\n[bold]Registros encontrados:[/bold] {len(items)}")

        if items:
            # Crear tabla con los resultados
            table = Table(title="Historial de Traducciones", show_header=True, header_style="bold magenta")
            table.add_column("ID", style="dim", width=20)
            table.add_column("Usuario", style="cyan", width=12)
            table.add_column("Texto", style="white")
            table.add_column("Traducción", style="green")
            table.add_column("Idiomas", style="yellow", width=10)

            for item in items[:5]:  # Mostrar máximo 5 registros
                user_display = f"[bold yellow]{item.get('userId', 'N/A')}[/bold yellow]" if item.get('userId') == STUDENT_ID else item.get('userId', 'N/A')
                table.add_row(
                    item.get("id", "N/A")[:20],
                    user_display,
                    item.get("text", "N/A"),
                    item.get("result", "N/A"),
                    f"{item.get('sourceLang', 'N/A')}→{item.get('targetLang', 'N/A')}"
                )

            console.print(table)
    else:
        console.print(JSON(response.text))


def create_history(base_url, headers):
    """
    POST /api/v1/history - Crea un nuevo registro de traducción

    Args:
        base_url: URL base de la API
        headers: Headers HTTP para la petición

    Returns:
        str: ID del registro creado o None si falla
    """
    console.print("\n" + "="*70)
    console.print(Panel.fit(
        f"[bold green]POST - Crear Registro[/bold green]\n"
        f"Usuario: [bold yellow]{STUDENT_ID}[/bold yellow]",
        border_style="green"
    ))

    # Payload con datos de ejemplo
    payload = {
        "userId": STUDENT_ID,
        "sourceLang": "es",
        "targetLang": "en",
        "inputType": "text",
        "text": "Hola, ¿cómo estás?",
        "result": "Hello, how are you?"
    }

    # Mostrar payload
    console.print("\n[bold]Payload enviado:[/bold]")
    console.print(JSON.from_data(payload))

    # Realizar petición POST
    url = f"{base_url}/history"
    console.print(f"\n[dim]URL: {url}[/dim]")

    response = requests.post(url, headers=headers, json=payload)

    # Mostrar código de estado
    status_color = "green" if response.status_code == 201 else "red"
    console.print(f"\n[{status_color}]Status Code: {response.status_code}[/{status_color}]")

    # Mostrar respuesta
    if response.status_code == 201:
        data = response.json()
        record_id = data.get("id")

        console.print("\n[bold green]✓ Registro creado exitosamente[/bold green]")
        console.print(f"[bold]ID:[/bold] [cyan]{record_id}[/cyan]")
        console.print(f"[bold]Usuario:[/bold] [yellow]{data.get('userId')}[/yellow]")
        console.print(f"[bold]Traducción:[/bold] {data.get('text')} → {data.get('result')}")

        return record_id
    else:
        console.print(JSON(response.text))
        return None


def get_history_by_id(base_url, headers, record_id):
    """
    GET /api/v1/history/{id} - Obtiene un registro específico por ID

    Args:
        base_url: URL base de la API
        headers: Headers HTTP para la petición
        record_id: ID del registro a obtener
    """
    console.print("\n" + "="*70)
    console.print(Panel.fit(
        f"[bold blue]GET - Obtener Registro por ID[/bold blue]\n"
        f"ID: [cyan]{record_id}[/cyan]",
        border_style="blue"
    ))

    # Realizar petición GET
    url = f"{base_url}/history/{record_id}"
    console.print(f"[dim]URL: {url}[/dim]")

    response = requests.get(url, headers=headers)

    # Mostrar código de estado
    status_color = "green" if response.status_code == 200 else "red"
    console.print(f"\n[{status_color}]Status Code: {response.status_code}[/{status_color}]")

    # Mostrar respuesta
    if response.status_code == 200:
        data = response.json()

        # Crear panel con los detalles
        details = f"""
[bold]ID:[/bold] [cyan]{data.get('id')}[/cyan]
[bold]Usuario:[/bold] [yellow]{data.get('userId')}[/yellow]
[bold]Tipo de entrada:[/bold] {data.get('inputType')}
[bold]Idioma origen:[/bold] {data.get('sourceLang')}
[bold]Idioma destino:[/bold] {data.get('targetLang')}
[bold]Texto original:[/bold] {data.get('text')}
[bold]Traducción:[/bold] [green]{data.get('result')}[/green]
[bold]Timestamp:[/bold] {data.get('ts')}
        """

        console.print(Panel(details.strip(), title="Detalles del Registro", border_style="blue"))
    else:
        console.print(JSON(response.text))


def update_history(base_url, headers, record_id):
    """
    PUT /api/v1/history/{id} - Actualiza un registro existente

    Args:
        base_url: URL base de la API
        headers: Headers HTTP para la petición
        record_id: ID del registro a actualizar
    """
    console.print("\n" + "="*70)
    console.print(Panel.fit(
        f"[bold yellow]PUT - Actualizar Registro[/bold yellow]\n"
        f"ID: [cyan]{record_id}[/cyan]",
        border_style="yellow"
    ))

    # Payload con datos actualizados
    payload = {
        "result": "Hi, how's it going?",
        "text": "Hola, ¿cómo te va?"
    }

    # Mostrar payload
    console.print("\n[bold]Datos a actualizar:[/bold]")
    console.print(JSON.from_data(payload))

    # Realizar petición PUT
    url = f"{base_url}/history/{record_id}"
    console.print(f"\n[dim]URL: {url}[/dim]")

    response = requests.put(url, headers=headers, json=payload)

    # Mostrar código de estado
    status_color = "green" if response.status_code == 200 else "red"
    console.print(f"\n[{status_color}]Status Code: {response.status_code}[/{status_color}]")

    # Mostrar respuesta
    if response.status_code == 200:
        data = response.json()

        console.print("\n[bold green]✓ Registro actualizado exitosamente[/bold green]")
        console.print(f"[bold]Nueva traducción:[/bold] {data.get('text')} → [green]{data.get('result')}[/green]")
        console.print(f"[bold]Usuario:[/bold] [yellow]{data.get('userId')}[/yellow]")
    else:
        console.print(JSON(response.text))


def delete_history(base_url, headers, record_id):
    """
    DELETE /api/v1/history/{id} - Elimina un registro

    Args:
        base_url: URL base de la API
        headers: Headers HTTP para la petición
        record_id: ID del registro a eliminar
    """
    console.print("\n" + "="*70)
    console.print(Panel.fit(
        f"[bold red]DELETE - Eliminar Registro[/bold red]\n"
        f"ID: [cyan]{record_id}[/cyan]",
        border_style="red"
    ))

    # Realizar petición DELETE
    url = f"{base_url}/history/{record_id}"
    console.print(f"[dim]URL: {url}[/dim]")

    response = requests.delete(url, headers=headers)

    # Mostrar código de estado
    status_color = "green" if response.status_code in [200, 204] else "red"
    console.print(f"\n[{status_color}]Status Code: {response.status_code}[/{status_color}]")

    # Mostrar resultado
    if response.status_code in [200, 204]:
        console.print("\n[bold green]✓ Registro eliminado exitosamente[/bold green]")
    else:
        console.print(JSON(response.text))


def main(base_url):
    """
    Función principal que ejecuta todas las operaciones CRUD en orden

    Args:
        base_url: URL base de la API
    """
    # Banner inicial
    console.print("\n")
    console.print(Panel.fit(
        f"[bold white]Cliente de Prueba - API History[/bold white]\n"
        f"[cyan]Estudiante:[/cyan] [bold yellow]{STUDENT_ID}[/bold yellow]\n"
        f"[cyan]API:[/cyan] {base_url}",
        title="🚀 Actividad 08",
        border_style="bold blue"
    ))

    # Obtener headers de autenticación
    headers = get_auth_headers(base_url)

    # 1. Crear un nuevo registro (POST)
    record_id = create_history(base_url, headers)

    if record_id:
        # 2. Obtener el registro creado por ID (GET por ID)
        get_history_by_id(base_url, headers, record_id)

        # 3. Listar registros existentes (GET con filtros)
        console.print("\n[dim]→ Verificando que el registro aparece en la lista...[/dim]")
        list_history(base_url, headers)

        # 4. Actualizar el registro (PUT)
        update_history(base_url, headers, record_id)

        # 5. Obtener el registro actualizado (GET por ID)
        console.print("\n[dim]→ Verificando la actualización...[/dim]")
        get_history_by_id(base_url, headers, record_id)

        # 6. Eliminar el registro (DELETE)
        delete_history(base_url, headers, record_id)

        # 7. Verificar que fue eliminado (GET con filtros)
        console.print("\n[dim]→ Verificando que el registro fue eliminado...[/dim]")
        list_history(base_url, headers)
    else:
        console.print("\n[red]✗ No se pudo crear el registro. Operaciones subsecuentes canceladas.[/red]")

    # Banner final
    console.print("\n")
    console.print(Panel.fit(
        "[bold green]✓ Todas las operaciones CRUD completadas[/bold green]",
        border_style="green"
    ))


if __name__ == "__main__":
    # Configurar argumentos de línea de comandos
    parser = argparse.ArgumentParser(
        description="Cliente de prueba para el endpoint /api/v1/history con Rich"
    )
    parser.add_argument(
        "--base",
        default="http://localhost:8080/api/v1",
        help="URL base de la API (default: http://localhost:8080/api/v1)"
    )

    args = parser.parse_args()

    # Ejecutar cliente
    main(args.base)
