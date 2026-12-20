
import json
from backend.database import get_db_connection


def create_incident(
    sensor_id, severity, latitude, longitude,
    impact_force, vehicle_speed, timestamp,
    reason=None, indicators_detected=None, sensor_summary=None
):
    connection = get_db_connection()

    cursor = connection.execute("""
        INSERT INTO incidents (
            sensor_id, severity, latitude, longitude,
            impact_force, vehicle_speed, timestamp,
            reason, indicators_detected, sensor_summary
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        sensor_id, severity, latitude, longitude,
        impact_force, vehicle_speed, timestamp,
        reason,
        json.dumps(indicators_detected or []),
        json.dumps(sensor_summary or {})
    ))

    connection.commit()
    incident_id = cursor.lastrowid
    connection.close()

    return incident_id


def get_all_incidents():
    connection = get_db_connection()

    incidents = connection.execute("""
        SELECT * FROM incidents ORDER BY id DESC
    """).fetchall()

    connection.close()
    return [dict(incident) for incident in incidents]


def update_incident_status(incident_id, status):
    connection = get_db_connection()

    connection.execute("""
        UPDATE incidents SET status = ? WHERE id = ?
    """, (status, incident_id))

    connection.commit()
    connection.close()

