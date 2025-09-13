#!/usr/bin/env python3
"""
FastMCP server providing hotel reservation management tools.
"""

import asyncio
import json
import os
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from fastmcp import FastMCP
import uuid

# Global reservation storage (in-memory for this demo)
reservations_db: Dict[str, Dict[str, Any]] = {}
services_db: Dict[str, Dict[str, Any]] = {}

# Initialize FastMCP server
mcp = FastMCP("Hotel Reservation Server")

@mcp.tool()
def create_reservation(
    guest_name: str,
    check_in_date: str,
    check_out_date: str,
    room_type: str = "standard",
    num_guests: int = 1
) -> Dict[str, Any]:
    """
    Create a new hotel reservation.

    Args:
        guest_name: Full name of the guest
        check_in_date: Check-in date in YYYY-MM-DD format
        check_out_date: Check-out date in YYYY-MM-DD format
        room_type: Type of room (standard, deluxe, suite)
        num_guests: Number of guests

    Returns:
        Dictionary with reservation details including reservation_id
    """
    try:
        # Validate dates
        check_in = datetime.strptime(check_in_date, "%Y-%m-%d")
        check_out = datetime.strptime(check_out_date, "%Y-%m-%d")

        if check_in >= check_out:
            return {"error": "Check-out date must be after check-in date"}

        if check_in < datetime.now().date():
            return {"error": "Check-in date cannot be in the past"}

        # Generate reservation ID
        reservation_id = f"R{str(uuid.uuid4())[:8].upper()}"

        # Create reservation
        reservation = {
            "reservation_id": reservation_id,
            "guest_name": guest_name,
            "check_in_date": check_in_date,
            "check_out_date": check_out_date,
            "room_type": room_type,
            "num_guests": num_guests,
            "status": "confirmed",
            "created_at": datetime.now().isoformat(),
            "services": []
        }

        reservations_db[reservation_id] = reservation

        return {
            "success": True,
            "reservation": reservation
        }

    except ValueError as e:
        return {"error": f"Invalid date format. Use YYYY-MM-DD: {str(e)}"}
    except Exception as e:
        return {"error": f"Failed to create reservation: {str(e)}"}

@mcp.tool()
def get_reservation(reservation_id: str) -> Dict[str, Any]:
    """
    Retrieve a reservation by ID.

    Args:
        reservation_id: The reservation ID to look up

    Returns:
        Dictionary with reservation details or error message
    """
    if reservation_id not in reservations_db:
        return {"error": f"Reservation {reservation_id} not found"}

    return {
        "success": True,
        "reservation": reservations_db[reservation_id]
    }

@mcp.tool()
def update_reservation(
    reservation_id: str,
    guest_name: Optional[str] = None,
    check_in_date: Optional[str] = None,
    check_out_date: Optional[str] = None,
    room_type: Optional[str] = None,
    num_guests: Optional[int] = None
) -> Dict[str, Any]:
    """
    Update an existing reservation.

    Args:
        reservation_id: The reservation ID to update
        guest_name: New guest name (optional)
        check_in_date: New check-in date in YYYY-MM-DD format (optional)
        check_out_date: New check-out date in YYYY-MM-DD format (optional)
        room_type: New room type (optional)
        num_guests: New number of guests (optional)

    Returns:
        Dictionary with updated reservation details or error message
    """
    if reservation_id not in reservations_db:
        return {"error": f"Reservation {reservation_id} not found"}

    try:
        reservation = reservations_db[reservation_id].copy()

        # Update provided fields
        if guest_name is not None:
            reservation["guest_name"] = guest_name
        if check_in_date is not None:
            # Validate date format
            datetime.strptime(check_in_date, "%Y-%m-%d")
            reservation["check_in_date"] = check_in_date
        if check_out_date is not None:
            # Validate date format
            datetime.strptime(check_out_date, "%Y-%m-%d")
            reservation["check_out_date"] = check_out_date
        if room_type is not None:
            reservation["room_type"] = room_type
        if num_guests is not None:
            reservation["num_guests"] = num_guests

        # Validate dates if both are provided
        if "check_in_date" in reservation and "check_out_date" in reservation:
            check_in = datetime.strptime(reservation["check_in_date"], "%Y-%m-%d")
            check_out = datetime.strptime(reservation["check_out_date"], "%Y-%m-%d")

            if check_in >= check_out:
                return {"error": "Check-out date must be after check-in date"}

        reservation["updated_at"] = datetime.now().isoformat()
        reservations_db[reservation_id] = reservation

        return {
            "success": True,
            "reservation": reservation
        }

    except ValueError as e:
        return {"error": f"Invalid date format. Use YYYY-MM-DD: {str(e)}"}
    except Exception as e:
        return {"error": f"Failed to update reservation: {str(e)}"}

@mcp.tool()
def delete_reservation(reservation_id: str) -> Dict[str, Any]:
    """
    Cancel/delete a reservation.

    Args:
        reservation_id: The reservation ID to delete

    Returns:
        Dictionary with success status or error message
    """
    if reservation_id not in reservations_db:
        return {"error": f"Reservation {reservation_id} not found"}

    deleted_reservation = reservations_db.pop(reservation_id)

    return {
        "success": True,
        "message": f"Reservation {reservation_id} has been cancelled",
        "deleted_reservation": deleted_reservation
    }

@mcp.tool()
def list_reservations(
    guest_name: Optional[str] = None,
    status: Optional[str] = None,
    check_in_date: Optional[str] = None
) -> Dict[str, Any]:
    """
    List reservations with optional filters.

    Args:
        guest_name: Filter by guest name (optional)
        status: Filter by status (optional)
        check_in_date: Filter by check-in date in YYYY-MM-DD format (optional)

    Returns:
        Dictionary with list of matching reservations
    """
    try:
        filtered_reservations = []

        for reservation in reservations_db.values():
            # Apply filters
            if guest_name and guest_name.lower() not in reservation["guest_name"].lower():
                continue
            if status and reservation["status"] != status:
                continue  
            if check_in_date and reservation["check_in_date"] != check_in_date:
                continue

            filtered_reservations.append(reservation)

        return {
            "success": True,
            "reservations": filtered_reservations,
            "count": len(filtered_reservations)
        }

    except Exception as e:
        return {"error": f"Failed to list reservations: {str(e)}"}

@mcp.tool()
def add_service_to_reservation(reservation_id: str, service_name: str, service_details: Optional[str] = None) -> Dict[str, Any]:
    """
    Add a service to an existing reservation.

    Args:
        reservation_id: The reservation ID to add service to
        service_name: Name of the service (e.g., 'breakfast', 'parking')
        service_details: Additional details about the service (optional)

    Returns:
        Dictionary with updated reservation or error message
    """
    if reservation_id not in reservations_db:
        return {"error": f"Reservation {reservation_id} not found"}

    try:
        reservation = reservations_db[reservation_id]

        # Initialize services list if it doesn't exist
        if "services" not in reservation:
            reservation["services"] = []

        # Check if service already exists
        existing_services = [s["name"] for s in reservation["services"]]
        if service_name in existing_services:
            return {"error": f"Service '{service_name}' already exists for this reservation"}

        # Add the service
        service = {
            "name": service_name,
            "details": service_details,
            "added_at": datetime.now().isoformat()
        }

        reservation["services"].append(service)
        reservation["updated_at"] = datetime.now().isoformat()

        return {
            "success": True,
            "message": f"Service '{service_name}' added to reservation {reservation_id}",
            "reservation": reservation
        }

    except Exception as e:
        return {"error": f"Failed to add service: {str(e)}"}

@mcp.tool()
def remove_service_from_reservation(reservation_id: str, service_name: str) -> Dict[str, Any]:
    """
    Remove a service from an existing reservation.

    Args:
        reservation_id: The reservation ID to remove service from
        service_name: Name of the service to remove

    Returns:
        Dictionary with updated reservation or error message
    """
    if reservation_id not in reservations_db:
        return {"error": f"Reservation {reservation_id} not found"}

    try:
        reservation = reservations_db[reservation_id]

        if "services" not in reservation:
            return {"error": "No services found for this reservation"}

        # Find and remove the service
        original_count = len(reservation["services"])
        reservation["services"] = [s for s in reservation["services"] if s["name"] != service_name]

        if len(reservation["services"]) == original_count:
            return {"error": f"Service '{service_name}' not found in reservation"}

        reservation["updated_at"] = datetime.now().isoformat()

        return {
            "success": True,
            "message": f"Service '{service_name}' removed from reservation {reservation_id}",
            "reservation": reservation
        }

    except Exception as e:
        return {"error": f"Failed to remove service: {str(e)}"}

@mcp.tool()
def list_available_services() -> Dict[str, Any]:
    """
    List all available hotel services.

    Returns:
        Dictionary with available services
    """
    # Load services from data file if exists
    services_file = "problems/003/data/services.json"
    if os.path.exists(services_file):
        try:
            with open(services_file, 'r') as f:
                services_data = json.load(f)
                return {
                    "success": True,
                    "services": services_data.get("available_services", [])
                }
        except Exception as e:
            pass

    # Default services if file doesn't exist
    default_services = [
        {
            "name": "breakfast",
            "description": "Continental breakfast served 7-10 AM",
            "price": 25.00,
            "category": "dining"
        },
        {
            "name": "parking", 
            "description": "Valet parking service",
            "price": 30.00,
            "category": "transportation"
        },
        {
            "name": "wifi",
            "description": "High-speed internet access",
            "price": 0.00,
            "category": "amenities"
        },
        {
            "name": "spa",
            "description": "Spa and wellness services",
            "price": 150.00,
            "category": "wellness"
        }
    ]

    return {
        "success": True,
        "services": default_services
    }

# Add some sample data for testing
def initialize_sample_data():
    """Initialize some sample reservations for testing"""
    sample_reservations = {
        "R123": {
            "reservation_id": "R123",
            "guest_name": "John Doe",
            "check_in_date": "2025-10-15",
            "check_out_date": "2025-10-18",
            "room_type": "deluxe",
            "num_guests": 2,
            "status": "confirmed",
            "created_at": "2025-09-12T10:00:00",
            "services": []
        }
    }

    reservations_db.update(sample_reservations)

if __name__ == "__main__":
    # Initialize sample data
    initialize_sample_data()

    # Run the MCP server
    mcp.run()
