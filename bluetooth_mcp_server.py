from mcp.server.fastmcp import FastMCP, Context
from typing import List, Dict, Any, Optional
import asyncio
import os
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

# Créer le serveur MCP
mcp = FastMCP("Bluetooth MCP Server")

# Récupérer les paramètres de configuration
BLUETOOTH_SCAN_DURATION = float(os.getenv('BLUETOOTH_SCAN_DURATION', '5.0'))
BLUETOOTH_INCLUDE_CLASSIC = os.getenv('BLUETOOTH_INCLUDE_CLASSIC', 'true').lower() == 'true'

# Enregistrer l'outil Bluetooth
@mcp.tool()
async def bluetooth_scan(
    duration: float = BLUETOOTH_SCAN_DURATION, 
    filter_name: Optional[str] = None, 
    include_classic: bool = BLUETOOTH_INCLUDE_CLASSIC
) -> Dict[str, Any]:
    """
    Effectue un scan des appareils Bluetooth à proximité.
    
    Args:
        duration: Durée du scan en secondes
        filter_name: Nom de l'appareil à filtrer
        include_classic: Inclure les appareils Bluetooth classiques
    
    Returns:
        Résultats du scan Bluetooth
    """
    try:
        from bleak import BleakScanner
        
        # Scanner les appareils BLE
        devices = await BleakScanner.discover(timeout=duration)
        
        # Filtrer les appareils
        filtered_devices = []
        for device in devices:
            device_info = {
                "name": device.name or "Unknown",
                "address": device.address,
                "rssi": device.rssi if device.rssi else "N/A",
                "type": "BLE"
            }
            
            # Filtrer par nom si spécifié
            if filter_name and filter_name.lower() not in (device.name or "").lower():
                continue
            
            filtered_devices.append(device_info)
        
        return {
            "success": True,
            "devices": filtered_devices,
            "count": len(filtered_devices),
            "scan_duration": duration,
            "include_classic": include_classic
        }
    
    except Exception as e:
        return {
            "error": f"Bluetooth scan failed: {str(e)}",
            "details": str(e),
            "success": False
        }

# Point d'entrée principal
if __name__ == "__main__":
    mcp.run()