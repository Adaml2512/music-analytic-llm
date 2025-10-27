"""
Script to run similarity demos from the Testing folder.
"""

import os
import sys
import subprocess
from pathlib import Path


def run_demo(demo_file: str, description: str):
    """Run a specific demo script."""
    print(f"\n🎵 Running {description}")
    print("=" * 50)
    
    try:
        # Change to Testing directory
        os.chdir("Testing")
        
        # Run the demo
        result = subprocess.run([sys.executable, demo_file], 
                              capture_output=True, text=True)
        
        # Print output
        if result.stdout:
            print(result.stdout)
        
        if result.stderr:
            print("Errors:")
            print(result.stderr)
        
        # Change back to root directory
        os.chdir("..")
        
        return result.returncode == 0
        
    except Exception as e:
        print(f"❌ Error running {demo_file}: {e}")
        return False


def main():
    """Run all similarity demos."""
    print("🎵 ScoreSense - Similarity Demo Runner")
    print("=" * 50)
    
    # Ensure demo_output directory exists
    os.makedirs("demo_output", exist_ok=True)
    
    # List of demos to run
    demos = [
        ("simple_similarity_demo.py", "Simple Similarity Demo"),
        ("working_segment_demo.py", "Working Segment Demo"),
        ("final_similarity_demo.py", "Final Comprehensive Demo")
    ]
    
    successful_demos = 0
    
    for demo_file, description in demos:
        if run_demo(demo_file, description):
            successful_demos += 1
            print(f"✅ {description} completed successfully")
        else:
            print(f"❌ {description} failed")
    
    print(f"\n🎉 Demo Summary:")
    print(f"  Successful: {successful_demos}/{len(demos)}")
    print(f"  Output directory: demo_output/")
    
    # Show what's in the demo_output directory
    if Path("demo_output").exists():
        print(f"\n📁 Demo Output Files:")
        for file in Path("demo_output").iterdir():
            if file.is_file():
                print(f"  - {file.name}")


if __name__ == "__main__":
    main()
