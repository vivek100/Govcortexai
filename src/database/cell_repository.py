"""
Cell Repository - CRUD operations for bi_cells table
"""
import hashlib
from typing import List, Optional
from datetime import datetime
from src.database.connection import snowflake_session


class CellRepository:
    """Repository for managing calculation cells"""
    
    def get_by_id(self, cell_id: str) -> Optional[dict]:
        """Get a cell by ID"""
        with snowflake_session() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT cell_id, cell_type, name, description, code, code_hash,
                       status, approved_by, approved_at, version, tags, 
                       requested_by, created_at, updated_at, parent_id, comments
                FROM bi_cells
                WHERE cell_id = %s
            """, (cell_id,))
            
            row = cursor.fetchone()
            cursor.close()
            
            if row:
                return self._row_to_dict(row)
            return None
    
    def get_by_status(self, status: str) -> List[dict]:
        """Get all cells with given status"""
        with snowflake_session() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT cell_id, cell_type, name, description, code, code_hash,
                       status, approved_by, approved_at, version, tags, 
                       requested_by, created_at, updated_at, parent_id, comments
                FROM bi_cells
                WHERE status = %s
                ORDER BY created_at DESC
            """, (status,))
            
            rows = cursor.fetchall()
            cursor.close()
            
            return [self._row_to_dict(row) for row in rows]
    
    def create_cell(self, cell_data: dict) -> str:
        """
        Create a new cell
        
        Args:
            cell_data: Dictionary with cell fields
            
        Returns:
            cell_id of created cell
        """
        # Calculate code hash
        code_hash = hashlib.sha256(cell_data["code"].encode()).hexdigest()
        
        with snowflake_session() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO bi_cells (
                    cell_id, cell_type, name, description, code, code_hash,
                    status, tags, requested_by
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                cell_data["cell_id"],
                cell_data["cell_type"],
                cell_data["name"],
                cell_data["description"],
                cell_data["code"],
                code_hash,
                cell_data.get("status", "pending"),
                cell_data.get("tags", []),
                cell_data.get("requested_by", "system")
            ))
            
            conn.commit()
            cursor.close()
            
        return cell_data["cell_id"]
    
    def approve_cell(self, cell_id: str, reviewer: str) -> bool:
        """Approve a pending cell"""
        with snowflake_session() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE bi_cells
                SET status = 'approved',
                    approved_by = %s,
                    approved_at = CURRENT_TIMESTAMP(),
                    updated_at = CURRENT_TIMESTAMP()
                WHERE cell_id = %s
            """, (reviewer, cell_id))
            
            conn.commit()
            affected = cursor.rowcount
            cursor.close()
            
        return affected > 0
    
    def reject_cell(self, cell_id: str, reviewer: str, reason: str = "") -> bool:
        """Reject a pending cell"""
        with snowflake_session() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE bi_cells
                SET status = 'rejected',
                    approved_by = %s,
                    comments = %s,
                    updated_at = CURRENT_TIMESTAMP()
                WHERE cell_id = %s
            """, (reviewer, reason, cell_id))
            
            conn.commit()
            affected = cursor.rowcount
            cursor.close()
            
        return affected > 0
    
    def search_approved_cells(self, search_term: str, limit: int = 5) -> List[dict]:
        """
        Search approved cells using Cortex Search
        
        Args:
            search_term: Search query
            limit: Number of results
            
        Returns:
            List of matching cells
        """
        with snowflake_session() as conn:
            cursor = conn.cursor()
            
            # Use Cortex Search Service
            cursor.execute(f"""
                SELECT * FROM TABLE(
                    cell_search_service!SEARCH(%s, %s)
                )
            """, (search_term, limit))
            
            rows = cursor.fetchall()
            cursor.close()
            
            # Convert to dict format
            results = []
            for row in rows:
                results.append({
                    "cell_id": row[0],
                    "name": row[1],
                    "description": row[2],
                    "tags": row[3],
                    "status": row[4],
                    "cell_type": row[5],
                    "code": row[6]
                })
            
            return results
    
    def _row_to_dict(self, row) -> dict:
        """Convert database row to dictionary"""
        return {
            "cell_id": row[0],
            "cell_type": row[1],
            "name": row[2],
            "description": row[3],
            "code": row[4],
            "code_hash": row[5],
            "status": row[6],
            "approved_by": row[7],
            "approved_at": row[8],
            "version": row[9],
            "tags": row[10],
            "requested_by": row[11],
            "created_at": row[12],
            "updated_at": row[13],
            "parent_id": row[14],
            "comments": row[15]
        }
