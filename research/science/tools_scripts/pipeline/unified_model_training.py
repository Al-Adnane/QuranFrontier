#!/usr/bin/env python3
"""
UNIFIED MODEL TRAINING PIPELINE

Trains ALL QuranFrontier models on complete extracted dataset.

Models trained:
1. Isnad GNN (Graph Neural Network for hadith authentication)
2. Quantum Deontic Reasoner (Quantum probability for legal reasoning)
3. NeuroSymbolic Fiqh Engine (Neural + symbolic integration)
4. Tafsir Analysis Model (Multi-label classification)
5. Maqasid Field Theory (Algebraic QFT for Islamic objectives)
6. Consciousness Metrics (IIT Φ, GWT coherence)

Usage:
    python3 docs/unified_model_training.py --all
    python3 docs/unified_model_training.py --model isnad_gnn
    python3 docs/unified_model_training.py --evaluate

Author: QuranFrontier AI Research
Date: March 16, 2026
"""

import os
import sys
import json
import argparse
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, Dataset
from torch.optim import AdamW
from torch.optim.lr_scheduler import CosineAnnealingLR

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('nomos/data/training.log')
    ]
)
logger = logging.getLogger(__name__)


# ============================================================================
# DATASETS
# ============================================================================

class HadithDataset(Dataset):
    """Dataset for hadith-based models"""
    
    def __init__(self, data_path: str, max_length: int = 512):
        self.data = self.load_data(data_path)
        self.max_length = max_length
        
    def load_data(self, path: str) -> List[Dict]:
        """Load hadith data from JSON"""
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if isinstance(data, dict):
            # Extract from nested structure
            if 'extractions' in data:
                data = data['extractions']
            elif 'hadiths' in data:
                data = data['hadiths']
        
        return data
    
    def __len__(self):
        return len(self.data)
    
    def __getitem__(self, idx):
        item = self.data[idx]
        
        # Extract text and label
        text = item.get('arabic_text', '') or item.get('text', '')
        label = item.get('grade', item.get('authenticity', 'unknown'))
        
        return {
            'text': text,
            'label': label,
            'index': idx,
        }


class IsnadGraphDataset(Dataset):
    """Graph dataset for isnad chain analysis"""
    
    def __init__(self, chains_path: str):
        self.chains = self.load_chains(chains_path)
        
    def load_chains(self, path: str) -> List[Dict]:
        """Load isnad chains from JSON"""
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if isinstance(data, dict):
            if 'chains' in data:
                data = data['chains']
        
        return data
    
    def __len__(self):
        return len(self.chains)
    
    def __getitem__(self, idx):
        chain = self.chains[idx]
        
        return {
            'chain_id': chain.get('id', idx),
            'narrators': chain.get('narrators', []),
            'edges': chain.get('edges', []),
            'label': chain.get('authenticity', 'unknown'),
            'features': chain.get('features', {}),
        }


# ============================================================================
# MODEL WRAPPERS
# ============================================================================

class ModelTrainer:
    """Base class for all model trainers"""
    
    def __init__(self, model: nn.Module, config: Dict):
        self.model = model
        self.config = config
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model.to(self.device)
        
        # Training state
        self.current_epoch = 0
        self.best_metrics = {}
        self.training_history = []
        
    def train_epoch(self, dataloader: DataLoader) -> Dict:
        """Train for one epoch"""
        raise NotImplementedError
    
    def evaluate(self, dataloader: DataLoader) -> Dict:
        """Evaluate model"""
        raise NotImplementedError
    
    def save_checkpoint(self, path: str):
        """Save model checkpoint"""
        checkpoint = {
            'model_state_dict': self.model.state_dict(),
            'config': self.config,
            'current_epoch': self.current_epoch,
            'best_metrics': self.best_metrics,
            'training_history': self.training_history,
            'timestamp': datetime.now().isoformat(),
        }
        torch.save(checkpoint, path)
        logger.info(f"Checkpoint saved to {path}")
    
    def load_checkpoint(self, path: str):
        """Load model checkpoint"""
        checkpoint = torch.load(path, map_location=self.device)
        self.model.load_state_dict(checkpoint['model_state_dict'])
        self.current_epoch = checkpoint['current_epoch']
        self.best_metrics = checkpoint['best_metrics']
        self.training_history = checkpoint['training_history']
        logger.info(f"Checkpoint loaded from {path}")


class IsnadGNNTrainer(ModelTrainer):
    """Trainer for Isnad GNN model"""
    
    def __init__(self, model, config):
        super().__init__(model, config)
        
        self.optimizer = AdamW(
            model.parameters(),
            lr=config.get('lr', 1e-3),
            weight_decay=config.get('weight_decay', 1e-4),
        )
        
        self.scheduler = CosineAnnealingLR(
            self.optimizer,
            T_max=config.get('epochs', 100),
            eta_min=config.get('min_lr', 1e-6),
        )
        
        self.criterion = nn.CrossEntropyLoss()
    
    def train_epoch(self, dataloader: DataLoader) -> Dict:
        self.model.train()
        total_loss = 0
        predictions = []
        labels = []
        
        for batch in dataloader:
            # Move to device
            # Note: Actual implementation depends on graph data structure
            
            self.optimizer.zero_grad()
            
            # Forward pass
            outputs = self.model(batch)
            loss = self.criterion(outputs['logits'], batch['labels'])
            
            # Backward pass
            loss.backward()
            torch.nn.utils.clip_grad_norm_(self.model.parameters(), 1.0)
            self.optimizer.step()
            
            total_loss += loss.item()
            predictions.extend(outputs['logits'].argmax(dim=-1).cpu().numpy())
            labels.extend(batch['labels'].cpu().numpy())
        
        self.scheduler.step()
        
        # Compute metrics
        accuracy = np.mean(np.array(predictions) == np.array(labels))
        
        return {
            'loss': total_loss / len(dataloader),
            'accuracy': accuracy,
            'lr': self.scheduler.get_last_lr()[0],
        }
    
    def evaluate(self, dataloader: DataLoader) -> Dict:
        self.model.eval()
        predictions = []
        labels = []
        
        with torch.no_grad():
            for batch in dataloader:
                outputs = self.model(batch)
                predictions.extend(outputs['logits'].argmax(dim=-1).cpu().numpy())
                labels.extend(batch['labels'].cpu().numpy())
        
        predictions = np.array(predictions)
        labels = np.array(labels)
        
        return {
            'accuracy': np.mean(predictions == labels),
            'predictions': predictions.tolist(),
            'labels': labels.tolist(),
        }


class QuantumDeonticTrainer(ModelTrainer):
    """Trainer for Quantum Deontic Reasoner"""
    
    def __init__(self, model, config):
        super().__init__(model, config)
        
        self.optimizer = AdamW(
            model.parameters(),
            lr=config.get('lr', 5e-4),
        )
        
        self.criterion = nn.KLDivLoss(reduction='batchmean')
    
    def train_epoch(self, dataloader: DataLoader) -> Dict:
        self.model.train()
        total_loss = 0
        
        for batch in dataloader:
            self.optimizer.zero_grad()
            
            # Prepare quantum state
            state = self.model.prepare_state(batch['text'])
            
            # Measure in correct basis
            measurement = self.model.measure(state, batch.get('madhhab'))
            
            # Compute loss (KL divergence from target distribution)
            target_dist = self.create_target_distribution(batch['label'])
            loss = self.criterion(
                torch.log(measurement['probabilities']),
                target_dist,
            )
            
            loss.backward()
            self.optimizer.step()
            
            total_loss += loss.item()
        
        return {
            'loss': total_loss / len(dataloader),
        }
    
    def create_target_distribution(self, label: str) -> torch.Tensor:
        """Create target probability distribution for label"""
        deontic_modes = ['wajib', 'mandub', 'mubah', 'makruh', 'haram']
        label_to_idx = {mode: i for i, mode in enumerate(deontic_modes)}
        
        target = torch.zeros(len(deontic_modes), device=self.device)
        if label in label_to_idx:
            target[label_to_idx[label]] = 1.0
        
        return target


class NeuroSymbolicFiqhTrainer(ModelTrainer):
    """Trainer for NeuroSymbolic Fiqh Engine"""
    
    def __init__(self, model, config):
        super().__init__(model, config)
        
        self.optimizer = AdamW(
            model.parameters(),
            lr=config.get('lr', 2e-5),  # Lower LR for BERT-based models
        )
        
        self.criterion = nn.CrossEntropyLoss()
    
    def train_epoch(self, dataloader: DataLoader) -> Dict:
        self.model.train()
        total_loss = 0
        predictions = []
        labels = []
        
        for batch in dataloader:
            self.optimizer.zero_grad()
            
            # Forward pass with explanation
            outputs = self.model(batch['text'], return_explanation=True)
            
            # Combined loss: classification + symbolic consistency
            classification_loss = self.criterion(
                outputs['ruling'],
                batch['label'],
            )
            
            symbolic_loss = outputs.get('symbolic_loss', 0)
            total_batch_loss = classification_loss + 0.1 * symbolic_loss
            
            total_batch_loss.backward()
            torch.nn.utils.clip_grad_norm_(self.model.parameters(), 1.0)
            self.optimizer.step()
            
            total_loss += total_batch_loss.item()
            predictions.extend(outputs['ruling'].argmax(dim=-1).cpu().numpy())
            labels.extend(batch['label'].cpu().numpy())
        
        accuracy = np.mean(np.array(predictions) == np.array(labels))
        
        return {
            'loss': total_loss / len(dataloader),
            'accuracy': accuracy,
        }


# ============================================================================
# MAIN TRAINING PIPELINE
# ============================================================================

class UnifiedTrainingPipeline:
    """
    Unified pipeline for training all QuranFrontier models
    """
    
    def __init__(self, config_path: str = 'nomos/data/training_config.json'):
        self.config = self.load_config(config_path)
        self.trainers = {}
        self.results = {}
        
    def load_config(self, path: str) -> Dict:
        """Load training configuration"""
        if os.path.exists(path):
            with open(path, 'r') as f:
                return json.load(f)
        
        # Default configuration
        return {
            'batch_size': 32,
            'epochs': 100,
            'learning_rate': 1e-3,
            'weight_decay': 1e-4,
            'gradient_accumulation_steps': 4,
            'early_stopping_patience': 10,
            'save_every_epochs': 5,
            'device': 'cuda' if torch.cuda.is_available() else 'cpu',
        }
    
    def initialize_model(self, model_name: str) -> nn.Module:
        """Initialize model by name"""
        if model_name == 'isnad_gnn':
            from core.nomos.reasoning.isnad_gnn import IsnadGNN
            return IsnadGNN(
                narrator_dim=512,
                hidden_dim=1024,
                n_heads=16,
                n_layers=6,
            )
        
        elif model_name == 'quantum_deontic':
            from core.nomos.reasoning.quantum_deontic import QuantumDeonticReasoner
            return QuantumDeonticReasoner(hilbert_dim=32)
        
        elif model_name == 'neurosymbolic_fiqh':
            from core.nomos.reasoning.neurosymbolic_fiqh import NeuroSymbolicFiqhEngine
            return NeuroSymbolicFiqhEngine()
        
        else:
            raise ValueError(f"Unknown model: {model_name}")
    
    def train_model(self, model_name: str):
        """Train single model"""
        logger.info(f"Training {model_name}...")
        
        # Initialize model
        model = self.initialize_model(model_name)
        
        # Initialize trainer
        if model_name == 'isnad_gnn':
            trainer = IsnadGNNTrainer(model, self.config)
        elif model_name == 'quantum_deontic':
            trainer = QuantumDeonticTrainer(model, self.config)
        elif model_name == 'neurosymbolic_fiqh':
            trainer = NeuroSymbolicFiqhTrainer(model, self.config)
        else:
            trainer = ModelTrainer(model, self.config)
        
        self.trainers[model_name] = trainer
        
        # Load data
        if model_name == 'isnad_gnn':
            dataset = IsnadGraphDataset('hadith/data/model_ready_data/isnad_chains.json')
        else:
            dataset = HadithDataset('hadith/data/extracted_knowledge/mathematical_extractions.json')
        
        dataloader = DataLoader(
            dataset,
            batch_size=self.config['batch_size'],
            shuffle=True,
            collate_fn=self.collate_fn,
        )
        
        # Training loop
        for epoch in range(self.config['epochs']):
            trainer.current_epoch = epoch
            
            # Train
            train_metrics = trainer.train_epoch(dataloader)
            
            # Evaluate
            eval_metrics = trainer.evaluate(dataloader)
            
            # Log
            logger.info(
                f"Epoch {epoch+1}/{self.config['epochs']} - "
                f"Train Loss: {train_metrics['loss']:.4f}, "
                f"Accuracy: {eval_metrics.get('accuracy', 0):.4f}"
            )
            
            # Save checkpoint
            if (epoch + 1) % self.config['save_every_epochs'] == 0:
                trainer.save_checkpoint(
                    f"nomos/data/checkpoints/{model_name}_epoch{epoch+1}.pt"
                )
            
            # Early stopping check
            if self.should_early_stop(trainer):
                logger.info("Early stopping triggered")
                break
        
        # Final evaluation
        final_metrics = trainer.evaluate(dataloader)
        self.results[model_name] = final_metrics
        
        logger.info(f"Training complete for {model_name}")
        logger.info(f"Final accuracy: {final_metrics.get('accuracy', 0):.4f}")
    
    def train_all_models(self):
        """Train all models"""
        models = [
            'isnad_gnn',
            'quantum_deontic',
            'neurosymbolic_fiqh',
        ]
        
        for model_name in models:
            self.train_model(model_name)
    
    def collate_fn(self, batch):
        """Collate function for dataloader"""
        return {
            'text': [item['text'] for item in batch],
            'label': torch.tensor([item.get('label', 0) for item in batch]),
        }
    
    def should_early_stop(self, trainer: ModelTrainer) -> bool:
        """Check if early stopping should trigger"""
        if len(trainer.training_history) < self.config['early_stopping_patience']:
            return False
        
        recent = trainer.training_history[-self.config['early_stopping_patience']:]
        if not any(m > recent[0] for m in recent):
            return True
        
        return False
    
    def save_results(self, path: str = 'nomos/data/training_results.json'):
        """Save training results"""
        with open(path, 'w') as f:
            json.dump({
                'results': self.results,
                'config': self.config,
                'timestamp': datetime.now().isoformat(),
            }, f, indent=2)


def main():
    parser = argparse.ArgumentParser(description='Unified Model Training')
    parser.add_argument('--all', action='store_true', help='Train all models')
    parser.add_argument('--model', type=str, help='Train specific model')
    parser.add_argument('--evaluate', action='store_true', help='Evaluate only')
    parser.add_argument('--config', type=str, default='nomos/data/training_config.json')
    
    args = parser.parse_args()
    
    # Initialize pipeline
    pipeline = UnifiedTrainingPipeline(args.config)
    
    if args.all:
        pipeline.train_all_models()
    elif args.model:
        pipeline.train_model(args.model)
    elif args.evaluate:
        # Evaluation mode
        logger.info("Evaluation mode - not implemented yet")
    
    # Save results
    pipeline.save_results()


if __name__ == '__main__':
    main()
