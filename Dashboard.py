import os
import subprocess
import sys
from pathlib import Path
from typing import List, Optional

class ScriptDashboard:
    """Sistema de menú para explorar y ejecutar scripts Python organizados en carpetas."""
    
    def __init__(self, base_path: Optional[Path] = None):
        self.base_path = base_path or Path(__file__).parent.resolve()
        self.color_reset = "\033[0m"
        self.color_menu = "\033[1;36m"    # Cyan brillante
        self.color_warning = "\033[1;33m" # Amarillo brillante
        self.color_error = "\033[1;31m"   # Rojo brillante
        self.color_success = "\033[1;32m" # Verde brillante
        
        # Detectar terminal disponible para sistemas Unix
        self.available_terminal = self._detect_terminal()
    
    def _detect_terminal(self) -> str:
        """Detecta terminal disponible en sistemas Unix."""
        if os.name == 'nt':
            return 'cmd'
        
        terminals = ['xterm', 'gnome-terminal', 'konsole', 'xfce4-terminal', 'lxterminal']
        for term in terminals:
            if subprocess.run(['which', term], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0:
                return term
        return 'xterm'  # Fallback
    
    def _clear_screen(self):
        """Limpia la pantalla de forma multiplataforma."""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def _mostrar_titulo(self, titulo: str):
        """Muestra un título formateado."""
        print(f"\n{self.color_menu}{'=' * 60}")
        print(f"  {titulo}")
        print(f"{'=' * 60}{self.color_reset}")
    
    def _advertencia_seguridad(self):
        """Muestra advertencia de seguridad antes de ejecutar scripts."""
        print(f"\n{self.color_warning}⚠️  ADVERTENCIA DE SEGURIDAD:")
        print(f"Este script se ejecutará con tus permisos actuales.")
        print(f"Nunca ejecutes scripts de fuentes no confiables.")
        print(f"¿Estás seguro de que deseas continuar?{self.color_reset}")
    
    def listar_carpetas(self, ruta: Path) -> List[Path]:
        """Lista carpetas ordenadas en una ruta, con manejo de errores robusto."""
        try:
            if not ruta.exists():
                print(f"{self.color_error}❌ Error: La ruta no existe: {ruta}{self.color_reset}")
                return []
            
            if not ruta.is_dir():
                print(f"{self.color_error}❌ Error: La ruta no es un directorio: {ruta}{self.color_reset}")
                return []
            
            carpetas = [p for p in ruta.iterdir() if p.is_dir() and not p.name.startswith('.')]
            return sorted(carpetas, key=lambda x: x.name.lower())
        
        except PermissionError:
            print(f"{self.color_error}❌ Error: Permiso denegado para acceder a: {ruta}{self.color_reset}")
            return []
        except Exception as e:
            print(f"{self.color_error}❌ Error inesperado al listar carpetas: {e}{self.color_reset}")
            return []
    
    def listar_scripts(self, ruta: Path) -> List[Path]:
        """Lista scripts Python en una carpeta."""
        try:
            if not ruta.exists() or not ruta.is_dir():
                return []
            
            scripts = [p for p in ruta.iterdir() 
                      if p.is_file() 
                      and p.suffix.lower() == '.py'
                      and not p.name.startswith('.')]
            return sorted(scripts, key=lambda x: x.name.lower())
        
        except Exception as e:
            print(f"{self.color_error}❌ Error al listar scripts: {e}{self.color_reset}")
            return []
    
    def mostrar_codigo(self, ruta_script: Path) -> bool:
        """Muestra el contenido de un script con numeración de líneas."""
        try:
            with open(ruta_script, 'r', encoding='utf-8') as f:
                lineas = f.readlines()
            
            self._mostrar_titulo(f"Código: {ruta_script.name}")
            for i, linea in enumerate(lineas, 1):
                print(f"{i:4d}: {linea}", end='')
            print()
            return True
        
        except FileNotFoundError:
            print(f"{self.color_error}❌ Error: Archivo no encontrado{self.color_reset}")
            return False
        except UnicodeDecodeError:
            print(f"{self.color_error}❌ Error: Codificación no soportada (intenta UTF-8){self.color_reset}")
            return False
        except Exception as e:
            print(f"{self.color_error}❌ Error al leer el archivo: {e}{self.color_reset}")
            return False
    
    def ejecutar_codigo(self, ruta_script: Path):
        """Ejecuta un script Python con opciones seguras y multiplataforma."""
        self._advertencia_seguridad()
        confirm = input("Escribe 'ejecutar' para confirmar o presiona Enter para cancelar: ").strip().lower()
        if confirm != 'ejecutar':
            print(f"{self.color_warning}⚠️  Ejecución cancelada por el usuario.{self.color_reset}")
            return
        
        try:
            if os.name == 'nt':  # Windows
                # cmd /k mantiene la ventana abierta después de ejecutar
                subprocess.Popen(['cmd', '/k', sys.executable, str(ruta_script)])
            else:  # Unix/Linux/macOS
                if self.available_terminal == 'gnome-terminal':
                    subprocess.Popen(['gnome-terminal', '--', 'bash', '-c', 
                                    f'{sys.executable} "{ruta_script}"; echo; read -p "Presiona Enter para cerrar..."'])
                elif self.available_terminal == 'konsole':
                    subprocess.Popen(['konsole', '-e', 'bash', '-c', 
                                    f'{sys.executable} "{ruta_script}"; echo; read -p "Presiona Enter para cerrar..."'])
                else:  # xterm y otros
                    subprocess.Popen([self.available_terminal, '-hold', '-e', 
                                    sys.executable, str(ruta_script)])
            
            print(f"{self.color_success}✅ Script ejecutándose en una nueva ventana...{self.color_reset}")
        
        except FileNotFoundError:
            print(f"{self.color_error}❌ Error: Terminal '{self.available_terminal}' no disponible. "
                  f"Intenta instalarlo o ejecutar directamente: {sys.executable} {ruta_script}{self.color_reset}")
        except Exception as e:
            print(f"{self.color_error}❌ Error al ejecutar el script: {e}{self.color_reset}")
    
    def menu_generico(self, titulo: str, opciones: List[str], permite_regresar: bool = True) -> int:
        """Menú reutilizable con validación robusta."""
        while True:
            self._clear_screen()
            self._mostrar_titulo(titulo)
            
            for i, opcion in enumerate(opciones, 1):
                print(f"  {i}. {opcion}")
            
            if permite_regresar:
                print(f"  0. ← Regresar")
            
            print(f"\n{self.color_menu}Elige una opción:{self.color_reset} ", end='')
            eleccion = input().strip()
            
            if permite_regresar and eleccion == '0':
                return 0
            
            if eleccion.isdigit():
                idx = int(eleccion)
                if 1 <= idx <= len(opciones):
                    return idx
            
            print(f"{self.color_error}❌ Opción inválida. Intenta de nuevo.{self.color_reset}")
            input("Presiona Enter para continuar...")
    
    def menu_principal(self):
        """Menú principal con detección dinámica de unidades/carpetas."""
        while True:
            carpetas = self.listar_carpetas(self.base_path)
            
            if not carpetas:
                print(f"{self.color_error}❌ No se encontraron carpetas de unidades en: {self.base_path}{self.color_reset}")
                input("Presiona Enter para salir...")
                break
            
            opciones = [f"{c.name} {'📁' if any(c.iterdir()) else '(vacío)'}" for c in carpetas]
            idx = self.menu_generico("Menú Principal - Dashboard", opciones)
            
            if idx == 0:
                print("\n👋 ¡Hasta luego!")
                break
            
            self.menu_carpetas(carpetas[idx - 1])
    
    def menu_carpetas(self, ruta_unidad: Path):
        """Menú para navegar subcarpetas dentro de una unidad."""
        while True:
            carpetas = self.listar_carpetas(ruta_unidad)
            
            if not carpetas:
                print(f"{self.color_warning}⚠️  No hay subcarpetas en {ruta_unidad.name}{self.color_reset}")
                input("Presiona Enter para regresar...")
                break
            
            opciones = [c.name for c in carpetas]
            idx = self.menu_generico(f"Unidad: {ruta_unidad.name}", opciones)
            
            if idx == 0:
                break
            
            self.menu_scripts(carpetas[idx - 1])
    
    def menu_scripts(self, ruta_carpeta: Path):
        """Menú para ver y ejecutar scripts en una carpeta."""
        while True:
            scripts = self.listar_scripts(ruta_carpeta)
            
            if not scripts:
                print(f"{self.color_warning}⚠️  No hay scripts Python en esta carpeta{self.color_reset}")
                input("Presiona Enter para regresar...")
                break
            
            opciones = [s.name for s in scripts]
            idx = self.menu_generico(f"Scripts en: {ruta_carpeta.name}", opciones, permite_regresar=False)
            
            if idx == 0:
                break
            
            if idx == 9:  # Atajo para regresar al menú principal
                return
            
            script_seleccionado = scripts[idx - 1]
            
            # Mostrar código
            self.mostrar_codigo(script_seleccionado)
            
            # Opciones después de ver el código
            print(f"\n{self.color_menu}¿Qué deseas hacer?")
            print("  1. Ejecutar script")
            print("  2. Ver código nuevamente")
            print("  0. Regresar al menú de scripts")
            print(f"Elige una opción:{self.color_reset} ", end='')
            
            accion = input().strip()
            if accion == '1':
                self.ejecutar_codigo(script_seleccionado)
                input("\nPresiona Enter para continuar...")
            elif accion == '2':
                continue
            elif accion == '0':
                break
            else:
                print(f"{self.color_warning}⚠️  Opción no válida.{self.color_reset}")
                input("Presiona Enter para continuar...")

def main():
    """Punto de entrada del dashboard."""
    dashboard = ScriptDashboard()
    
    # Verificación de seguridad inicial
    print(f"\n{dashboard.color_warning}🔒 Verificación de seguridad:")
    print(f"Directorio base: {dashboard.base_path.resolve()}")
    print(f"Este programa permite ejecutar scripts Python.{dashboard.color_reset}")
    
    confirm = input("¿Deseas continuar? (sí/no): ").strip().lower()
    if confirm not in ['sí', 'si', 'yes', 'y']:
        print("👋 Programa terminado por el usuario.")
        return
    
    dashboard.menu_principal()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{ScriptDashboard().color_warning}⚠️  Operación cancelada por el usuario.{ScriptDashboard().color_reset}")
    except Exception as e:
        print(f"\n{ScriptDashboard().color_error}❌ Error crítico: {e}{ScriptDashboard().color_reset}")
        sys.exit(1)