import redis
import json
from typing import Dict, Any, Optional
from datetime import datetime
import hashlib


class CheckpointManager:
    """Redis-backed checkpoint and queue management for distributed extraction"""

    def __init__(self, host='localhost', port=6379, db=0):
        """Initialize Redis connection"""
        self.redis = redis.StrictRedis(host=host, port=port, db=db, decode_responses=True)
        self.ensure_connection()

    def ensure_connection(self):
        """Test Redis connection, raise ConnectionError if unavailable"""
        try:
            self.redis.ping()
        except redis.ConnectionError:
            raise ConnectionError("Cannot connect to Redis server at configured host:port")

    def save_checkpoint(self, agent_id: str, checkpoint: Dict[str, Any]) -> bool:
        """
        Save agent checkpoint for recovery
        - Add timestamp
        - Compute hash for integrity
        - Store in Redis with 24-hour TTL
        Returns: True if successful
        """
        checkpoint['timestamp'] = datetime.now().isoformat()
        checkpoint['hash'] = self._compute_hash(checkpoint)
        self.redis.set(f"checkpoint:{agent_id}", json.dumps(checkpoint), ex=86400)
        return True

    def get_checkpoint(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve agent checkpoint from Redis
        - Return None if not found
        - Verify hash integrity
        - Remove hash before returning
        """
        data = self.redis.get(f"checkpoint:{agent_id}")
        if not data:
            return None

        checkpoint = json.loads(data)
        stored_hash = checkpoint.pop('hash', None)

        if stored_hash and self._compute_hash(checkpoint) != stored_hash:
            raise ValueError(f"Checkpoint integrity check failed for {agent_id}")

        return checkpoint

    def queue_batch(self, queue_name: str, batch: Dict[str, Any]) -> bool:
        """
        Queue a batch for processing
        - Use RPUSH (append to right, FIFO queue)
        - Serialize to JSON
        Returns: True if successful
        """
        self.redis.rpush(queue_name, json.dumps(batch))
        return True

    def get_batch(self, queue_name: str) -> Optional[Dict[str, Any]]:
        """
        Get next batch from queue (FIFO)
        - Use LPOP (pop from left)
        - Deserialize from JSON
        - Return None if queue empty
        """
        data = self.redis.lpop(queue_name)
        return json.loads(data) if data else None

    def get_queue_length(self, queue_name: str) -> int:
        """Get pending batches in queue"""
        return self.redis.llen(queue_name)

    def clear_queue(self, queue_name: str) -> bool:
        """Clear all batches from queue"""
        return bool(self.redis.delete(queue_name))

    def _compute_hash(self, data: Dict[str, Any]) -> str:
        """Compute SHA256 hash of checkpoint for integrity verification"""
        json_str = json.dumps(data, sort_keys=True)
        return hashlib.sha256(json_str.encode()).hexdigest()
