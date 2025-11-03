"""
Pattern 237: Translation Agent

Purpose: Multi-language translation with context preservation, quality checking, and dialect support.
Implements automatic language detection, translation memory, and terminology management.
"""

from typing import Dict, Any, List, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from collections import defaultdict
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


class TranslationQuality(Enum):
    """Translation quality levels."""
    DRAFT = "draft"  # Quick, basic translation
    STANDARD = "standard"  # Good quality
    PROFESSIONAL = "professional"  # High quality
    CERTIFIED = "certified"  # Legal/official level


class TranslationStyle(Enum):
    """Translation style preferences."""
    FORMAL = "formal"
    INFORMAL = "informal"
    TECHNICAL = "technical"
    CREATIVE = "creative"
    LITERAL = "literal"


@dataclass
class TranslationMemoryEntry:
    """Entry in translation memory."""
    source_text: str
    target_text: str
    source_lang: str
    target_lang: str
    quality: TranslationQuality
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class Translation:
    """A translation result."""
    source_text: str
    translated_text: str
    source_lang: str
    target_lang: str
    quality: TranslationQuality
    style: TranslationStyle
    confidence: float = 0.0
    detected_lang: Optional[str] = None
    alternatives: List[str] = field(default_factory=list)
    preserved_terms: Dict[str, str] = field(default_factory=dict)


class TranslationAgent:
    """
    Translation Agent - Multi-language translation with quality control.
    
    Features:
    - Automatic language detection
    - Multi-language support
    - Translation memory for consistency
    - Terminology management
    - Quality levels
    - Style preferences
    - Context preservation
    - Alternative translations
    """
    
    def __init__(self, name: str):
        self.name = name
        self.llm = ChatOpenAI(model="gpt-4", temperature=0.3)
        
        # Translation resources
        self.translation_memory: List[TranslationMemoryEntry] = []
        self.terminology: Dict[str, Dict[str, str]] = defaultdict(dict)  # term -> {lang: translation}
        self.supported_languages: Set[str] = {
            "English", "Spanish", "French", "German", "Italian", "Portuguese",
            "Chinese", "Japanese", "Korean", "Arabic", "Russian", "Hindi"
        }
        
        # Statistics
        self.statistics: Dict[str, Any] = {
            "total_translations": 0,
            "languages_used": defaultdict(int),
            "quality_distribution": {q.value: 0 for q in TranslationQuality},
            "memory_hits": 0
        }
    
    def translate(self,
                  text: str,
                  target_lang: str,
                  source_lang: Optional[str] = None,
                  quality: TranslationQuality = TranslationQuality.STANDARD,
                  style: TranslationStyle = TranslationStyle.FORMAL) -> Translation:
        """Translate text to target language."""
        
        # Detect source language if not provided
        if source_lang is None:
            source_lang = self._detect_language(text)
        
        # Check translation memory
        memory_match = self._check_translation_memory(text, source_lang, target_lang)
        if memory_match:
            self.statistics["memory_hits"] += 1
            return memory_match
        
        # Apply terminology
        terms_to_preserve = self._extract_terms(text, source_lang, target_lang)
        
        # Perform translation
        translated_text = self._perform_translation(
            text, source_lang, target_lang, quality, style, terms_to_preserve
        )
        
        # Generate alternatives
        alternatives = self._generate_alternatives(text, source_lang, target_lang, 2)
        
        # Calculate confidence
        confidence = self._calculate_confidence(text, translated_text, quality)
        
        # Create translation object
        translation = Translation(
            source_text=text,
            translated_text=translated_text,
            source_lang=source_lang,
            target_lang=target_lang,
            quality=quality,
            style=style,
            confidence=confidence,
            detected_lang=source_lang,
            alternatives=alternatives,
            preserved_terms=terms_to_preserve
        )
        
        # Add to translation memory
        self._add_to_memory(translation)
        
        # Update statistics
        self.statistics["total_translations"] += 1
        self.statistics["languages_used"][f"{source_lang}->{target_lang}"] += 1
        self.statistics["quality_distribution"][quality.value] += 1
        
        return translation
    
    def _detect_language(self, text: str) -> str:
        """Detect source language of text."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", "Detect the language of the given text. "
                      "Return only the language name (e.g., 'English', 'Spanish', 'French')."),
            ("human", f"Text: {text[:200]}\n\nLanguage:")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({})
        
        detected = str(response.content).strip()
        return detected if detected in self.supported_languages else "English"
    
    def _perform_translation(self,
                            text: str,
                            source_lang: str,
                            target_lang: str,
                            quality: TranslationQuality,
                            style: TranslationStyle,
                            preserve_terms: Dict[str, str]) -> str:
        """Perform the actual translation."""
        
        quality_instructions = {
            TranslationQuality.DRAFT: "Provide a quick, basic translation focusing on meaning.",
            TranslationQuality.STANDARD: "Provide an accurate translation with natural flow.",
            TranslationQuality.PROFESSIONAL: "Provide a high-quality, polished translation with attention to nuance.",
            TranslationQuality.CERTIFIED: "Provide a precise, formal translation suitable for official documents."
        }
        
        style_instructions = {
            TranslationStyle.FORMAL: "Use formal language and professional tone.",
            TranslationStyle.INFORMAL: "Use casual, conversational language.",
            TranslationStyle.TECHNICAL: "Maintain technical terminology and precision.",
            TranslationStyle.CREATIVE: "Adapt idioms and expressions creatively.",
            TranslationStyle.LITERAL: "Translate as literally as possible while maintaining sense."
        }
        
        terms_note = ""
        if preserve_terms:
            terms_list = ", ".join([f"'{k}' as '{v}'" for k, v in preserve_terms.items()])
            terms_note = f"\n\nPreserve these terms: {terms_list}"
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are an expert translator from {source_lang} to {target_lang}. "
                      f"{quality_instructions.get(quality, '')} "
                      f"{style_instructions.get(style, '')} "
                      f"Maintain the original meaning, tone, and context.{terms_note}"),
            ("human", f"Translate to {target_lang}:\n\n{text}")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({})
        
        return str(response.content).strip()
    
    def _generate_alternatives(self,
                               text: str,
                               source_lang: str,
                               target_lang: str,
                               count: int) -> List[str]:
        """Generate alternative translations."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"Provide {count} alternative translations from {source_lang} to {target_lang}. "
                      f"Each alternative should capture different nuances or phrasings. "
                      f"Return only the translations, one per line."),
            ("human", f"Text: {text}")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({})
        
        alternatives = [line.strip() for line in str(response.content).split('\n') if line.strip()]
        return alternatives[:count]
    
    def _extract_terms(self, text: str, source_lang: str, target_lang: str) -> Dict[str, str]:
        """Extract and translate terminology."""
        preserved = {}
        
        # Check terminology database
        for term, translations in self.terminology.items():
            if term.lower() in text.lower() and target_lang in translations:
                preserved[term] = translations[target_lang]
        
        return preserved
    
    def _check_translation_memory(self,
                                  text: str,
                                  source_lang: str,
                                  target_lang: str) -> Optional[Translation]:
        """Check if translation exists in memory."""
        for entry in self.translation_memory:
            if (entry.source_text == text and
                entry.source_lang == source_lang and
                entry.target_lang == target_lang):
                
                return Translation(
                    source_text=entry.source_text,
                    translated_text=entry.target_text,
                    source_lang=entry.source_lang,
                    target_lang=entry.target_lang,
                    quality=entry.quality,
                    style=TranslationStyle.FORMAL,
                    confidence=1.0,
                    detected_lang=source_lang
                )
        
        return None
    
    def _add_to_memory(self, translation: Translation):
        """Add translation to memory."""
        entry = TranslationMemoryEntry(
            source_text=translation.source_text,
            target_text=translation.translated_text,
            source_lang=translation.source_lang,
            target_lang=translation.target_lang,
            quality=translation.quality
        )
        
        self.translation_memory.append(entry)
        
        # Limit memory size
        if len(self.translation_memory) > 1000:
            self.translation_memory = self.translation_memory[-1000:]
    
    def _calculate_confidence(self, source: str, translation: str, quality: TranslationQuality) -> float:
        """Calculate translation confidence score."""
        # Simple heuristic (in production, use back-translation or BLEU score)
        base_confidence = {
            TranslationQuality.DRAFT: 0.6,
            TranslationQuality.STANDARD: 0.8,
            TranslationQuality.PROFESSIONAL: 0.9,
            TranslationQuality.CERTIFIED: 0.95
        }
        
        confidence = base_confidence.get(quality, 0.8)
        
        # Adjust based on length similarity
        len_ratio = len(translation) / len(source) if len(source) > 0 else 1.0
        if 0.5 <= len_ratio <= 2.0:
            confidence += 0.05
        
        return min(1.0, confidence)
    
    def add_terminology(self, term: str, translations: Dict[str, str]):
        """Add term to terminology database."""
        self.terminology[term].update(translations)
    
    def batch_translate(self, texts: List[str], target_lang: str, source_lang: Optional[str] = None) -> List[Translation]:
        """Translate multiple texts."""
        return [self.translate(text, target_lang, source_lang) for text in texts]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get translation statistics."""
        return {
            "name": self.name,
            "supported_languages": len(self.supported_languages),
            "memory_size": len(self.translation_memory),
            "terminology_entries": len(self.terminology),
            **self.statistics
        }


class TranslationPattern:
    """
    Translation Pattern - Manage translation agents.
    
    Coordinates multiple translation agents for different purposes.
    """
    
    def __init__(self):
        self.agents: Dict[str, TranslationAgent] = {}
    
    def create_agent(self, name: str) -> TranslationAgent:
        """Create a new translation agent."""
        agent = TranslationAgent(name)
        self.agents[name] = agent
        print(f"   Created translation agent: {name}")
        return agent
    
    def run(self,
            agent_name: str,
            text: str,
            target_lang: str,
            source_lang: Optional[str] = None,
            quality: TranslationQuality = TranslationQuality.STANDARD) -> Dict[str, Any]:
        """Perform translation using specified agent."""
        if agent_name not in self.agents:
            return {"error": f"Agent {agent_name} not found"}
        
        agent = self.agents[agent_name]
        translation = agent.translate(text, target_lang, source_lang, quality)
        
        print(f"\n=== Translation by {agent_name} ===")
        print(f"Source ({translation.source_lang}): {translation.source_text[:100]}...")
        print(f"Target ({translation.target_lang}): {translation.translated_text}")
        print(f"Quality: {translation.quality.value} | Confidence: {translation.confidence:.1%}")
        
        if translation.alternatives:
            print("\nAlternatives:")
            for i, alt in enumerate(translation.alternatives, 1):
                print(f"  {i}. {alt}")
        
        if translation.preserved_terms:
            print(f"\nPreserved Terms: {', '.join(translation.preserved_terms.keys())}")
        
        return {
            "agent": agent_name,
            "source_lang": translation.source_lang,
            "target_lang": translation.target_lang,
            "confidence": translation.confidence,
            "statistics": agent.get_statistics()
        }


# Example usage
if __name__ == "__main__":
    print("=== Translation Agent Pattern Demo ===\n")
    
    # Create pattern
    pattern = TranslationPattern()
    
    # Create agents
    print("1. Setting up translation agents...")
    
    universal_translator = pattern.create_agent("UniversalTranslator")
    technical_translator = pattern.create_agent("TechnicalTranslator")
    
    # Add terminology
    print("\n2. Adding terminology...")
    universal_translator.add_terminology("machine learning", {
        "Spanish": "aprendizaje automático",
        "French": "apprentissage automatique",
        "German": "maschinelles Lernen"
    })
    
    # Perform translations
    print("\n3. Performing translations...")
    
    text1 = "Artificial intelligence is transforming the way we live and work."
    result1 = pattern.run("UniversalTranslator", text1, "Spanish", quality=TranslationQuality.PROFESSIONAL)
    
    print("\n" + "="*60 + "\n")
    
    text2 = "Machine learning algorithms analyze data to make predictions."
    result2 = pattern.run("UniversalTranslator", text2, "French", source_lang="English")
    
    print("\n" + "="*60 + "\n")
    
    text3 = "The quick brown fox jumps over the lazy dog."
    result3 = pattern.run("UniversalTranslator", text3, "German", quality=TranslationQuality.STANDARD)
    
    # Print statistics
    print("\n" + "="*60)
    print("\n4. Translation Statistics:")
    stats = result3["statistics"]
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    print("\n✓ Multi-language translation with quality control complete!")

