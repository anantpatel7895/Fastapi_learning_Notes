"""
Main script to load prompts, call OpenAI API, and save responses
"""
import os
from datetime import datetime
from pathlib import Path
from openai_api import OpenAIClient


def load_topic(prompt_file: str) -> str:
    """
    Load topic from file
    
    Args:
        prompt_file: Path to the prompt file containing the topic
        
    Returns:
        str: Topic content from the file
    """
    prompt_path = Path("prompts") / prompt_file
    if not prompt_path.exists():
        raise FileNotFoundError(f"Topic file not found: {prompt_path}")
    
    with open(prompt_path, "r", encoding="utf-8") as f:
        return f.read().strip()


def load_system_prompt(system_prompt_file: str = "system_prompt.txt") -> str:
    """
    Load system prompt from file
    
    Args:
        system_prompt_file: Path to the system prompt file (default: system_prompt.txt)
        
    Returns:
        str: System prompt content from the file
    """
    prompt_path = Path("prompts") / system_prompt_file
    if not prompt_path.exists():
        raise FileNotFoundError(f"System prompt file not found: {prompt_path}")
    
    with open(prompt_path, "r", encoding="utf-8") as f:
        return f.read().strip()


def save_response(response: str, topic: str = None, output_filename: str = None) -> str:
    """
    Save response to markdown file
    
    Args:
        response: The response text to save
        topic: Topic name (used for filename if output_filename not provided)
        output_filename: Optional custom filename
        
    Returns:
        str: Path where the response was saved
    """
    responses_dir = Path("responses")
    responses_dir.mkdir(exist_ok=True)
    
    if output_filename is None:
        if topic:
            # Create clean filename from topic
            # Remove question marks, commas, and other special characters
            safe_topic = topic.lower()
            
            # Replace common words and punctuation
            safe_topic = safe_topic.replace('?', '')
            safe_topic = safe_topic.replace(',', '')
            safe_topic = safe_topic.replace('!', '')
            safe_topic = safe_topic.replace('(', '')
            safe_topic = safe_topic.replace(')', '')
            safe_topic = safe_topic.replace('[', '')
            safe_topic = safe_topic.replace(']', '')
            safe_topic = safe_topic.replace('{', '')
            safe_topic = safe_topic.replace('}', '')
            safe_topic = safe_topic.replace(':', '')
            safe_topic = safe_topic.replace(';', '')
            safe_topic = safe_topic.replace('"', '')
            safe_topic = safe_topic.replace("'", '')
            safe_topic = safe_topic.replace('/', '_')
            safe_topic = safe_topic.replace('\\', '_')
            
            # Replace multiple spaces with single underscore
            safe_topic = '_'.join(safe_topic.split())
            
            # Remove common filler words for cleaner filenames
            filler_words = ['what', 'is', 'are', 'the', 'a', 'an', 'how', 'why', 'when', 'where', 
                           'does', 'do', 'can', 'could', 'should', 'would', 'will', 'in', 'on', 
                           'at', 'to', 'for', 'of', 'with', 'and', 'or', 'but', 'it', 'its']
            
            words = safe_topic.split('_')
            # Keep first word even if it's a filler, remove others
            filtered_words = [words[0]] + [w for w in words[1:] if w not in filler_words and len(w) > 0]
            safe_topic = '_'.join(filtered_words)
            
            # Limit length and clean up
            safe_topic = safe_topic[:60].strip('_')
            
            output_filename = f"{safe_topic}.md"
        else:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"response_{timestamp}.md"
    
    output_path = responses_dir / output_filename
    
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(response)
    
    return str(output_path)


def main():
    """Main execution function"""
    print("=" * 60)
    print("OpenAI API Call Script")
    print("=" * 60)
    
    # Initialize OpenAI client
    try:
        client = OpenAIClient()
        print("✓ OpenAI client initialized successfully")
    except ValueError as e:
        print(f"✗ Error: {e}")
        return
    
    # Load system prompt
    print("\n📋 Loading system prompt...")
    try:
        system_prompt = load_system_prompt()
        print(f"✓ System prompt loaded ({len(system_prompt)} characters)")
    except FileNotFoundError as e:
        print(f"⚠️  Warning: {e}")
        print("   Using default system prompt")
        system_prompt = None
    
    # Load topic
    topic_file = "sample_prompt.txt"
    print(f"\n📄 Loading topic from: {topic_file}")
    
    try:
        topic = load_topic(topic_file)
        print(f"✓ Topic loaded: {topic}")
    except FileNotFoundError as e:
        print(f"✗ Error: {e}")
        return
    
    # Call OpenAI API for markdown explanation
    print("\n🤖 Calling OpenAI API to generate markdown documentation...")
    
    try:
        response = client.get_markdown_explanation(
            topic=topic,
            system_prompt=system_prompt,
            model="gpt-3.5-turbo",
            temperature=0.7,
            # max_tokens=3000
        )
        print(f"✓ Markdown response received ({len(response)} characters)")
    except Exception as e:
        print(f"✗ Error: {e}")
        return
    
    # Save response as markdown
    print("\n💾 Saving markdown response...")
    
    try:
        output_path = save_response(response, topic=topic, output_filename="what_is_garbase_collector_in_python.md")
        print(f"✓ Markdown saved to: {output_path}")
    except Exception as e:
        print(f"✗ Error saving response: {e}")
        return
    
    # Display response preview
    print(f"\n📝 Markdown preview:\n{'-' * 60}")
    preview_lines = response.split('\n')[:20]  # First 20 lines
    print('\n'.join(preview_lines))
    if len(response.split('\n')) > 20:
        print("...")
    print("-" * 60)
    
    print("\n✨ Done!")


if __name__ == "__main__":
    main()
