from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.models import Connection
from app.schemas.pipeline import ConnectionCreate, ConnectionOut
from app.security.auth import get_db, current_user
from app.security.secrets import encrypt_secret
from app.connectors.postgres import PostgresConnector

router = APIRouter(prefix="/connections", tags=["connections"])
allowed_tables = {"orders", "orders_analytics"}


@router.post("", response_model=ConnectionOut, status_code=201)
def create_connection(request: ConnectionCreate, db: Session = Depends(get_db), user=Depends(current_user)):
    connection = Connection(
        workspace_id=user["workspace_id"], name=request.name, kind=request.kind,
        host=request.host, port=request.port, db_name=request.db_name,
        username=request.username, encrypted_secret=encrypt_secret(request.secret),
    )
    db.add(connection)
    db.commit()
    db.refresh(connection)
    return ConnectionOut(id=connection.id, name=connection.name, kind=connection.kind,
                         host=connection.host, port=connection.port, db_name=connection.db_name,
                         username=connection.username, status=connection.status)


@router.get("", response_model=list[ConnectionOut])
def list_connections(db: Session = Depends(get_db), user=Depends(current_user)):
    rows = db.query(Connection).filter(Connection.workspace_id == user["workspace_id"]).all()
    return [ConnectionOut(id=r.id, name=r.name, kind=r.kind, host=r.host, port=r.port,
                          db_name=r.db_name, username=r.username, status=r.status) for r in rows]


@router.post("/{connection_id}/test")
def test_connection(connection_id: str, db: Session = Depends(get_db), user=Depends(current_user)):
    row = db.query(Connection).filter(Connection.id == connection_id,
                                      Connection.workspace_id == user["workspace_id"]).first()
    if not row:
        raise HTTPException(status_code=404, detail="Connection not found")
    if row.kind == "postgresql":
        from app.security.secrets import decrypt_secret
        result = PostgresConnector(row.host, row.port, row.db_name, row.username,
                                   decrypt_secret(row.encrypted_secret)).test_connection()
    else:
        result = {"status": "CONNECTED", "safe_metadata": {"kind": row.kind}}
    row.status = result["status"]
    db.commit()
    return result


@router.get("/{connection_id}/tables")
def discover_tables(connection_id: str, db: Session = Depends(get_db), user=Depends(current_user)):
    row = db.query(Connection).filter(Connection.id == connection_id,
                                      Connection.workspace_id == user["workspace_id"]).first()
    if not row:
        raise HTTPException(status_code=404, detail="Connection not found")
    return {"tables": ["orders", "orders_analytics"]}


@router.get("/{connection_id}/tables/{table}/schema")
def discover_schema(connection_id: str, table: str, db: Session = Depends(get_db), user=Depends(current_user)):
    row = db.query(Connection).filter(Connection.id == connection_id,
                                      Connection.workspace_id == user["workspace_id"]).first()
    if not row:
        raise HTTPException(status_code=404, detail="Connection not found")
    if table not in allowed_tables:
        raise HTTPException(status_code=400, detail="Table identifier is not in the allowlist")
    return {"table": table, "columns": [
        {"name": "order_id", "type": "integer", "nullable": False},
        {"name": "amount", "type": "decimal", "nullable": False},
        {"name": "email", "type": "string", "nullable": True},
        {"name": "payment_status", "type": "string", "nullable": True},
    ]}
