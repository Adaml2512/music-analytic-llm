"""
AI-generated explanations for music similarity results using OpenAI.
"""

import os
from typing import Dict, Any, Optional


SYSTEM_PROMPT = """You are a music analysis expert explaining similarity scores between musical pieces.

You understand how music similarity is calculated using the following methods:

OVERALL SIMILARITY:
- Uses sliding-window segment comparison (8 consecutive notes per segment)
- Compares feature vectors using Euclidean distance
- Finds the best-matching segment pair between two pieces
- Converts distance to similarity: similarity = 1 / (1 + distance)
- Lower distance = higher similarity (0-1 range, where 1.0 = perfect match)

CATEGORY-SPECIFIC SIMILARITIES:

1. MELODY SIMILARITY:
   - Measures: Melodic intervals (semitones) + contour counts (ups/downs/flats)
   - Formula: Euclidean distance over intervals and contour patterns
   - Higher similarity = more similar melodic patterns and direction

2. RHYTHM SIMILARITY:
   - Measures: Normalized note durations + nPVI (rhythm variability)
   - Formula: Euclidean distance over duration patterns and nPVI
   - Higher similarity = more similar rhythmic patterns and variability

3. STRUCTURE SIMILARITY:
   - Measures: Contour counts only (ups, downs, flats)
   - Formula: Euclidean distance over melodic shape
   - Higher similarity = more similar high-level melodic structure

METRIC PRIORITIES:
- Users can set priority weights (0-100%) for each metric
- 0% = metric excluded from calculation
- 100% = maximum priority
- Default = 50% for all metrics (equal consideration)

Your task: Explain why the top result is most similar, referencing the specific scores and how they relate to the calculation methods above. Be clear, concise, and user-friendly."""


def generate_explanation(
    uploaded_file: Dict[str, Any],
    top_result: Dict[str, Any],
    metric_weights: Dict[str, float],
    model: str = "gpt-3.5-turbo",
    temperature: float = 0.7,
    max_tokens: int = 500
) -> str:
    """Generate an AI explanation for why the top result is most similar.
    
    Args:
        uploaded_file: Dictionary with uploaded file info (title, composer, etc.)
        top_result: Dictionary with top similar piece info including:
            - title, composer
            - similarity (0-1)
            - distance
            - breakdown (melodic_similarity, rhythm_similarity, structural_similarity)
            - best_segment (uploaded and candidate indices)
        metric_weights: Dictionary with 'melody', 'rhythm', 'structure' weights (0.0-1.0)
        model: OpenAI model to use (default: gpt-3.5-turbo for cost efficiency)
        temperature: Sampling temperature (0.0-2.0)
        max_tokens: Maximum tokens in response
    
    Returns:
        Generated explanation text
    """
    try:
        from openai import OpenAI
    except ImportError:
        return "Error: OpenAI package not installed. Please install with: pip install openai"
    
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        return "Error: OPENAI_API_KEY environment variable not set. Please set it to use AI explanations."
    
    client = OpenAI(api_key=api_key)
    
    # Build user prompt with context
    user_prompt = f"""Explain why "{top_result.get('title', 'Unknown')}" by {top_result.get('composer', 'Unknown')} is the most similar piece to "{uploaded_file.get('title', 'Unknown')}" by {uploaded_file.get('composer', 'Unknown')}.

SIMILARITY SCORES:
- Overall Similarity: {(top_result.get('similarity', 0) * 100):.1f}%
- Distance: {top_result.get('distance', 0):.3f} (lower is better)

BREAKDOWN BY CATEGORY:
- Melody Similarity: {(top_result.get('breakdown', {}).get('melodic_similarity', 0) * 100):.1f}%
- Rhythm Similarity: {(top_result.get('breakdown', {}).get('rhythm_similarity', 0) * 100):.1f}%
- Structure Similarity: {(top_result.get('breakdown', {}).get('structural_similarity', 0) * 100):.1f}%

METRIC PRIORITIES USED:
- Melody: {metric_weights.get('melody', 0.5) * 100:.0f}%
- Rhythm: {metric_weights.get('rhythm', 0.5) * 100:.0f}%
- Structure: {metric_weights.get('structure', 0.5) * 100:.0f}%

BEST MATCHING SEGMENT:
- Uploaded file: notes {top_result.get('best_segment', {}).get('uploaded', {}).get('start', '?')} to {top_result.get('best_segment', {}).get('uploaded', {}).get('end', '?')}
- Similar piece: notes {top_result.get('best_segment', {}).get('candidate', {}).get('start', '?')} to {top_result.get('best_segment', {}).get('candidate', {}).get('end', '?')}

Provide a clear, concise explanation (2-3 paragraphs) that:
1. Explains why this piece is most similar overall
2. Breaks down what each similarity percentage means
3. Explains how the metric priorities affected the result
4. References the best-matching segment to show where the similarity was found"""
    
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        explanation = response.choices[0].message.content.strip()
        return explanation
    
    except Exception as e:
        return f"Error generating explanation: {str(e)}. Please check your OpenAI API key and connection."


def generate_explanation_safe(
    uploaded_file: Dict[str, Any],
    top_result: Dict[str, Any],
    metric_weights: Dict[str, float],
    **kwargs
) -> str:
    """Safe wrapper that handles errors gracefully.
    
    Returns a fallback message if AI generation fails.
    """
    try:
        return generate_explanation(uploaded_file, top_result, metric_weights, **kwargs)
    except Exception as e:
        return f"Unable to generate AI explanation: {str(e)}"

