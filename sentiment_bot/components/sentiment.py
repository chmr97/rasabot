from __future__ import annotations

from typing import Dict, Text, Any, List

from rasa.engine.graph import GraphComponent, ExecutionContext
from rasa.engine.recipes.default_recipe import DefaultV1Recipe
from rasa.engine.storage.resource import Resource
from rasa.engine.storage.storage import ModelStorage
from rasa.shared.nlu.training_data.message import Message
from rasa.shared.nlu.training_data.training_data import TrainingData
from rasa.nlu.tokenizers.tokenizer import Token
from rasa.shared.nlu.constants import ENTITIES, TEXT
#from rasa.nlu.utils.spacy_utils import SpacyModel, SpacyNLP
from rasa.nlu.extractors.extractor import EntityExtractorMixin

import os
import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer

import logging

# True  = bot uses the NEW method (compound score)
# False = bot uses the OLD method (largest of pos/neu/neg)
USE_COMPOUND = True

# TODO: Correctly register your component with its type
@DefaultV1Recipe.register(
    [DefaultV1Recipe.ComponentType.ENTITY_EXTRACTOR], is_trainable=False, #model_from = "SpacyNLP",
)
class SentimentAnalyzer(GraphComponent, EntityExtractorMixin):
    """Sentiment Analyzer which uses Vader."""
    
    def __init__(self, config: Dict[Text, Any]) -> None:
        """Initialize Sentiment Analyzer."""
        self._config = config
    
    #@classmethod
    #def required_components(cls) -> List[Type]:
    #    """Components that should be included in the pipeline before this component."""
    #    return [SpacyNLP]

    @staticmethod
    def get_default_config() -> Dict[Text, Any]:
        """The component's default config (see parent class for full docstring)."""
        return {
            # by default all dimensions recognized by spacy are returned
            # dimensions can be configured to contain an array of strings
            # with the names of the dimensions to filter for
            "dimensions": None
        }
    
    @classmethod
    def create(
        cls,
        config: Dict[Text, Any],
        model_storage: ModelStorage,
        resource: Resource,
        execution_context: ExecutionContext,
    ) -> GraphComponent:
        """Creates a new component."""
        return cls(config)

    #@staticmethod
    #def required_packages() -> List[Text]:
    #    """Lists required dependencies (see parent class for full docstring)."""
    #    return ["spacy"]


    def train(self, training_data: TrainingData) -> Resource:
       """Not needed, because the the model is pretrained"""
        

    #def process_training_data(self, training_data: TrainingData) -> TrainingData:
        # TODO: Implement this if your component augments the training data with
        #       tokens or message features which are used by other components
        #       during training.
    #    ...

    #    return training_data

    @staticmethod
    def convert_to_rasa(self, value, confidence):
        """Convert model output into the Rasa NLU compatible output format."""
        
        entity = {"value": value,
                  "confidence": confidence,
                  "entity": "sentiment",
                  "extractor": "sentiment_extractor"}

        return entity
        
    
    def process(self, messages: List[Message]) -> List[Message]:
        # TODO: This is the method which Rasa Open Source will call during inference.

        logger = logging.getLogger(__name__)
        
        nltk.data.path.insert(0, os.path.expanduser("~/nltk_data"))    

        for message in messages:
            
            try:
                
                sid = SentimentIntensityAnalyzer()
                txt = message.get(TEXT)
                res = sid.polarity_scores(txt)

                # vader returns four polarity scores: positive, negative, neutral and compound
                logger.info(f"VADER scores: {res}")

                # OLD method: largest of pos / neu / neg (compound ignored)
                scores = {k: v for k, v in res.items() if k != "compound"}
                key_old, value_old = max(scores.items(), key=lambda x: x[1])

                # NEW method: compound score (summary of the whole sentence)
                compound = res["compound"]
                if compound >= 0.05:
                    key_new = "pos"
                elif compound <= -0.05:
                    key_new = "neg"
                else:
                    key_new = "neu"
                value_new = abs(compound) if key_new != "neu" else res["neu"]

                logger.info(
                    f"Sentiment OLD (max): {key_old} ({value_old:.3f}) | "
                    f"NEW (compound): {key_new} ({compound:.3f})"
                )

                # the value that fills the slot and drives the bot's response
                if USE_COMPOUND:
                    key, value = key_new, value_new
                else:
                    key, value = key_old, value_old

                entities = [
                {
                    "entity": "sentiment",
                    "extractor": "sentiment_extractor",
                    "value": key,
                    "confidence": value,
                    # both results, for comparison only
                    "sentiment_old": key_old,
                    "confidence_old": value_old,
                    "sentiment_new": key_new,
                    "compound": compound
                }

                ]
                # keep entities found by earlier components instead of overwriting them
                message.set(
                    "entities", message.get("entities", []) + entities, add_to_output=True)

                logger.info(message.data)
            except:
                logger.info(message.data)
        
        return messages
    
#    def process(self, message: Message, **kwargs: Any) -> None:
#        print(message.data["text"])
