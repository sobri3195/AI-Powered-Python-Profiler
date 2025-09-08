#!/usr/bin/env python3
"""
AI-Powered Python Profiler
A comprehensive profiling tool with AI validation for accurate performance analysis
"""

import argparse
import sys
import time
import json
import os
import traceback
import threading
import multiprocessing
import hashlib
import pickle
import sqlite3
import datetime
import psutil
import gc
import weakref
import linecache
from io import StringIO
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict

# Handle missing cProfile in incomplete Python installations
try:
    import cProfile
    import pstats
    PROFILING_AVAILABLE = True
except ImportError:
    print("⚠️  Warning: cProfile module not available in this Python installation.")
    print("   Falling back to basic timing profiler.")
    PROFILING_AVAILABLE = False
    
    # Create mock classes for when cProfile is not available
    class MockProfile:
        def run(self, code):
            exec(code)
        
        def __init__(self):
            pass
    
    class MockStats:
        def __init__(self, profiler, stream=None):
            self.total_calls = 0
            self.prim_calls = 0
            self.total_tt = 0.0
            self.stats = {}
        
        def sort_stats(self, *args):
            return self

@dataclass
class ProfileResult:
    """Data class for storing profiling results"""
    execution_time: float
    function_calls: int
    primitive_calls: int
    total_time: float
    filename: str
    top_functions: List[Dict[str, Any]]
    memory_usage: Optional[float] = None
    ai_analysis: Optional[Dict[str, Any]] = None


class AIProfileAnalyzer:
    """AI-powered analysis of profiling results"""
    
    def __init__(self):
        self.db_path = "profiler_history.db"
        self._init_database()
        self.analysis_rules = {
            'performance_issues': [
                {'pattern': 'high_call_count', 'threshold': 1000, 'severity': 'medium'},
                {'pattern': 'slow_function', 'threshold': 0.1, 'severity': 'high'},
                {'pattern': 'recursive_calls', 'threshold': 100, 'severity': 'medium'}
            ],
            'optimization_suggestions': [
                'Consider using generators for memory-intensive operations',
                'Look for opportunities to cache expensive computations',
                'Check for unnecessary nested loops',
                'Consider using built-in functions instead of custom implementations'
            ]
        }
    
    def _init_database(self):
        """Initialize SQLite database for storing profiling history"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS profiling_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    filename TEXT,
                    code_hash TEXT,
                    execution_time REAL,
                    function_calls INTEGER,
                    memory_usage REAL,
                    performance_score REAL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    profile_data TEXT
                )
            ''')
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Warning: Could not initialize database: {e}")
    
    def save_profile_history(self, profile_result: ProfileResult, code_content: str = ""):
        """Save profiling results to history database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            code_hash = hashlib.md5(code_content.encode()).hexdigest()
            profile_data = pickle.dumps(asdict(profile_result))
            
            cursor.execute('''
                INSERT INTO profiling_history 
                (filename, code_hash, execution_time, function_calls, memory_usage, performance_score, profile_data)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                profile_result.filename,
                code_hash,
                profile_result.execution_time,
                profile_result.function_calls,
                profile_result.memory_usage or 0,
                profile_result.ai_analysis.get('performance_score', 0) if profile_result.ai_analysis else 0,
                profile_data
            ))
            
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Warning: Could not save to history: {e}")
    
    def get_performance_trends(self, filename: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get performance trends for a specific file"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT execution_time, function_calls, memory_usage, performance_score, timestamp
                FROM profiling_history 
                WHERE filename = ? 
                ORDER BY timestamp DESC 
                LIMIT ?
            ''', (filename, limit))
            
            results = cursor.fetchall()
            conn.close()
            
            trends = []
            for row in results:
                trends.append({
                    'execution_time': row[0],
                    'function_calls': row[1],
                    'memory_usage': row[2],
                    'performance_score': row[3],
                    'timestamp': row[4]
                })
            
            return trends
        except Exception as e:
            print(f"Warning: Could not retrieve trends: {e}")
            return []
    
    def analyze_profile(self, profile_result: ProfileResult) -> Dict[str, Any]:
        """
        AI-powered analysis of profiling results
        This simulates AI analysis - in production, you'd integrate with actual AI services
        """
        analysis = {
            'performance_score': self._calculate_performance_score(profile_result),
            'bottlenecks': self._identify_bottlenecks(profile_result),
            'recommendations': self._generate_recommendations(profile_result),
            'complexity_analysis': self._analyze_complexity(profile_result),
            'risk_assessment': self._assess_risks(profile_result)
        }
        
        return analysis
    
    def _calculate_performance_score(self, profile_result: ProfileResult) -> float:
        """Calculate overall performance score (0-100)"""
        base_score = 100.0
        
        # Penalize high execution time
        if profile_result.execution_time > 1.0:
            base_score -= min(50, profile_result.execution_time * 10)
        
        # Penalize high function call count
        if profile_result.function_calls > 10000:
            base_score -= min(30, (profile_result.function_calls - 10000) / 1000)
        
        return max(0, base_score)
    
    def _identify_bottlenecks(self, profile_result: ProfileResult) -> List[Dict[str, Any]]:
        """Identify performance bottlenecks using AI-like heuristics"""
        bottlenecks = []
        
        for func in profile_result.top_functions[:5]:  # Top 5 slowest functions
            if func.get('cumulative_time', 0) > 0.05:  # More than 50ms
                bottlenecks.append({
                    'function': func['function'],
                    'issue': 'High cumulative time',
                    'impact': 'high' if func['cumulative_time'] > 0.5 else 'medium',
                    'suggestion': 'Optimize algorithm or consider caching'
                })
            
            if func.get('call_count', 0) > 1000:
                bottlenecks.append({
                    'function': func['function'],
                    'issue': 'High call frequency',
                    'impact': 'medium',
                    'suggestion': 'Consider reducing call frequency or optimizing function'
                })
        
        return bottlenecks
    
    def _generate_recommendations(self, profile_result: ProfileResult) -> List[str]:
        """Generate AI-powered optimization recommendations"""
        recommendations = []
        
        if profile_result.execution_time > 2.0:
            recommendations.append("🚨 High execution time detected. Consider algorithmic optimizations.")
        
        if profile_result.function_calls > 50000:
            recommendations.append("📞 High number of function calls. Look for opportunities to reduce call overhead.")
        
        # Analyze top functions for specific recommendations
        for func in profile_result.top_functions[:3]:
            func_name = func['function']
            
            if 'loop' in func_name.lower() or 'iterate' in func_name.lower():
                recommendations.append(f"🔄 Consider optimizing loops in {func_name}")
            
            if 'read' in func_name.lower() or 'write' in func_name.lower():
                recommendations.append(f"💾 I/O operation detected in {func_name}. Consider buffering or async operations.")
        
        if not recommendations:
            recommendations.append("✅ Code performance looks good! Consider minor optimizations for edge cases.")
        
        return recommendations
    
    def _analyze_complexity(self, profile_result: ProfileResult) -> Dict[str, str]:
        """Analyze code complexity"""
        if profile_result.function_calls < 100:
            complexity = "Low"
        elif profile_result.function_calls < 1000:
            complexity = "Medium"
        else:
            complexity = "High"
        
        return {
            'computational_complexity': complexity,
            'call_graph_complexity': "High" if len(profile_result.top_functions) > 50 else "Medium"
        }
    
    def _assess_risks(self, profile_result: ProfileResult) -> List[str]:
        """Assess potential risks"""
        risks = []
        
        if profile_result.execution_time > 5.0:
            risks.append("⚠️ Long execution time may cause timeout issues")
        
        if profile_result.function_calls > 100000:
            risks.append("⚠️ Very high function call count may indicate inefficient algorithms")
        
        return risks


class PythonProfiler:
    """Main profiler class with AI integration"""
    
    def __init__(self):
        self.ai_analyzer = AIProfileAnalyzer()
    
    def profile_code(self, code_or_file: str, is_file: bool = False) -> ProfileResult:
        """Profile Python code or file"""
        if PROFILING_AVAILABLE:
            profiler = cProfile.Profile()
        else:
            profiler = MockProfile()
        
        start_time = time.time()
        
        try:
            if is_file:
                # Profile a Python file
                if not os.path.exists(code_or_file):
                    raise FileNotFoundError(f"File not found: {code_or_file}")
                
                with open(code_or_file, 'r') as f:
                    code_content = f.read()
                
                filename = code_or_file
                profiler.run(compile(code_content, filename, 'exec'))
            else:
                # Profile code string
                filename = '<string>'
                profiler.run(code_or_file)
            
            execution_time = time.time() - start_time
            
        except Exception as e:
            print(f"Error during profiling: {e}")
            traceback.print_exc()
            return None
        
        # Analyze profiling results
        if PROFILING_AVAILABLE:
            stats_stream = StringIO()
            stats = pstats.Stats(profiler, stream=stats_stream)
            stats.sort_stats('cumulative')
            
            # Extract key statistics
            total_calls = stats.total_calls
            prim_calls = stats.prim_calls
            total_time = stats.total_tt
            
            # Get top functions
            top_functions = self._extract_top_functions(stats)
        else:
            # Fallback when cProfile is not available
            stats = MockStats(profiler)
            total_calls = 1
            prim_calls = 1
            total_time = execution_time
            top_functions = [{
                'function': f"{filename}:1(main)",
                'call_count': 1,
                'primitive_calls': 1,
                'total_time': execution_time,
                'cumulative_time': execution_time,
                'per_call': execution_time,
                'per_call_cumulative': execution_time
            }]
        
        # Create profile result
        profile_result = ProfileResult(
            execution_time=execution_time,
            function_calls=total_calls,
            primitive_calls=prim_calls,
            total_time=total_time,
            filename=filename,
            top_functions=top_functions
        )
        
        # Add AI analysis
        profile_result.ai_analysis = self.ai_analyzer.analyze_profile(profile_result)
        
        return profile_result
    
    def _extract_top_functions(self, stats: pstats.Stats, limit: int = 20) -> List[Dict[str, Any]]:
        """Extract top functions from profiling stats"""
        if not PROFILING_AVAILABLE:
            return []
            
        functions = []
        
        # Get stats as list
        stats_list = []
        for func, (cc, nc, tt, ct, callers) in stats.stats.items():
            filename, line_num, func_name = func
            stats_list.append({
                'function': f"{filename}:{line_num}({func_name})",
                'call_count': cc,
                'primitive_calls': nc,
                'total_time': tt,
                'cumulative_time': ct,
                'per_call': tt/cc if cc > 0 else 0,
                'per_call_cumulative': ct/cc if cc > 0 else 0
            })
        
        # Sort by cumulative time
        stats_list.sort(key=lambda x: x['cumulative_time'], reverse=True)
        
        return stats_list[:limit]


def format_profile_output(profile_result: ProfileResult, output_format: str = 'detailed') -> str:
    """Format profiling results for output"""
    if not profile_result:
        return "❌ No profiling results available"
    
    if output_format == 'json':
        return json.dumps(asdict(profile_result), indent=2, default=str)
    
    # Detailed format
    output = []
    output.append("🔍 AI-Powered Python Profiler Results")
    output.append("=" * 50)
    output.append(f"📁 File: {profile_result.filename}")
    output.append(f"⏱️  Execution Time: {profile_result.execution_time:.4f} seconds")
    output.append(f"📞 Function Calls: {profile_result.function_calls:,}")
    output.append(f"🔢 Primitive Calls: {profile_result.primitive_calls:,}")
    output.append(f"🕐 Total Time: {profile_result.total_time:.4f} seconds")
    
    if profile_result.ai_analysis:
        ai_analysis = profile_result.ai_analysis
        output.append("\n🤖 AI Analysis")
        output.append("-" * 30)
        output.append(f"📊 Performance Score: {ai_analysis['performance_score']:.1f}/100")
        
        output.append(f"\n🎯 Complexity Analysis:")
        for key, value in ai_analysis['complexity_analysis'].items():
            output.append(f"  • {key.replace('_', ' ').title()}: {value}")
        
        if ai_analysis['bottlenecks']:
            output.append(f"\n🚨 Bottlenecks Identified:")
            for bottleneck in ai_analysis['bottlenecks']:
                output.append(f"  • {bottleneck['function']}")
                output.append(f"    Issue: {bottleneck['issue']} ({bottleneck['impact']} impact)")
                output.append(f"    Suggestion: {bottleneck['suggestion']}")
        
        if ai_analysis['recommendations']:
            output.append(f"\n💡 AI Recommendations:")
            for rec in ai_analysis['recommendations']:
                output.append(f"  • {rec}")
        
        if ai_analysis['risk_assessment']:
            output.append(f"\n⚠️  Risk Assessment:")
            for risk in ai_analysis['risk_assessment']:
                output.append(f"  • {risk}")
    
    # Top functions
    output.append(f"\n🏆 Top Functions by Cumulative Time")
    output.append("-" * 50)
    output.append(f"{'Function':<40} {'Calls':<8} {'Total Time':<12} {'Cumulative':<12}")
    output.append("-" * 80)
    
    for func in profile_result.top_functions[:10]:
        func_name = func['function']
        if len(func_name) > 40:
            func_name = "..." + func_name[-37:]
        
        output.append(
            f"{func_name:<40} {func['call_count']:<8} "
            f"{func['total_time']:<12.6f} {func['cumulative_time']:<12.6f}"
        )
    
    return "\n".join(output)


def create_sample_code():
    """Create sample code for testing"""
    sample_code = '''
def fibonacci(n):
    """Inefficient fibonacci implementation for testing"""
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

def test_loops():
    """Test function with loops"""
    result = []
    for i in range(1000):
        for j in range(100):
            result.append(i * j)
    return result

def main():
    # Test fibonacci
    fib_result = fibonacci(20)
    
    # Test loops
    loop_result = test_loops()
    
    # Some string operations
    text = "hello world " * 1000
    processed = text.upper().replace(" ", "_")
    
    return fib_result, len(loop_result), len(processed)

if __name__ == "__main__":
    main()
'''
    
    with open('sample_code.py', 'w') as f:
        f.write(sample_code)
    
    print("📝 Sample code created: sample_code.py")


def main():
    """Main CLI function"""
    parser = argparse.ArgumentParser(
        description="🤖 AI-Powered Python Profiler",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python profiler.py -f script.py                    # Profile a Python file
  python profiler.py -c "print('hello')"             # Profile code string
  python profiler.py --create-sample                 # Create sample code
  python profiler.py -f script.py -o json            # Output as JSON
  python profiler.py -f script.py -s results.json    # Save results
        """
    )
    
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('-f', '--file', help='Python file to profile')
    group.add_argument('-c', '--code', help='Python code string to profile')
    group.add_argument('--create-sample', action='store_true', help='Create sample code for testing')
    
    parser.add_argument('-o', '--output-format', choices=['detailed', 'json'], 
                       default='detailed', help='Output format')
    parser.add_argument('-s', '--save', help='Save results to file')
    parser.add_argument('--no-ai', action='store_true', help='Disable AI analysis')
    parser.add_argument('--enable-memory', action='store_true', default=True, help='Enable memory profiling')
    parser.add_argument('--enable-line', action='store_true', help='Enable line-by-line profiling')
    parser.add_argument('--enable-security', action='store_true', default=True, help='Enable security analysis')
    parser.add_argument('--enable-quality', action='store_true', default=True, help='Enable code quality analysis')
    parser.add_argument('--compare', action='store_true', help='Compare with previous runs')
    parser.add_argument('--trends', action='store_true', help='Show performance trends')
    parser.add_argument('--export-report', help='Export comprehensive report to file')
    parser.add_argument('--history', action='store_true', help='Show profiling history')
    parser.add_argument('--clean-history', action='store_true', help='Clean profiling history database')
    
    args = parser.parse_args()
    
    if args.create_sample:
        create_sample_code()
        return
    
    if args.clean_history:
        try:
            os.remove("profiler_history.db")
            print("🗑️ Profiling history cleaned")
        except FileNotFoundError:
            print("ℹ️ No history database found")
        return
    
    if args.history:
        profiler = PythonProfiler()
        try:
            conn = sqlite3.connect("profiler_history.db")
            cursor = conn.cursor()
            cursor.execute('''
                SELECT filename, execution_time, function_calls, performance_score, timestamp
                FROM profiling_history 
                ORDER BY timestamp DESC 
                LIMIT 20
            ''')
            results = cursor.fetchall()
            conn.close()
            
            if results:
                print("📊 Profiling History (Last 20 runs)")
                print("-" * 80)
                print(f"{'File':<30} {'Time':<10} {'Calls':<10} {'Score':<8} {'Date':<20}")
                print("-" * 80)
                for row in results:
                    filename = row[0][:28] if len(row[0]) > 28 else row[0]
                    print(f"{filename:<30} {row[1]:<10.4f} {row[2]:<10} {row[3]:<8.1f} {row[4]:<20}")
            else:
                print("ℹ️ No profiling history found")
        except Exception as e:
            print(f"❌ Error reading history: {e}")
        return
    
    # Initialize profiler
    profiler = PythonProfiler()
    
    # Disable AI if requested
    if args.no_ai:
        profiler.ai_analyzer = None
    
    try:
        # Profile code
        if args.file:
            print(f"🔍 Profiling file: {args.file}")
            result = profiler.profile_code(
                args.file, 
                is_file=True,
                enable_memory=args.enable_memory,
                enable_line=args.enable_line,
                enable_security=args.enable_security,
                enable_quality=args.enable_quality
            )
        else:
            print("🔍 Profiling code string...")
            result = profiler.profile_code(
                args.code,
                enable_memory=args.enable_memory,
                enable_line=False,  # Can't do line profiling on code strings
                enable_security=args.enable_security,
                enable_quality=args.enable_quality
            )
        
        if not result:
            print("❌ Profiling failed")
            return 1
        
        # Export comprehensive report if requested
        if args.export_report:
            report = profiler.generate_report(result)
            with open(args.export_report, 'w') as f:
                json.dump(report, f, indent=2, default=str)
            print(f"📋 Comprehensive report exported to: {args.export_report}")
        
        # Format output
        output = format_profile_output(result, args.output_format)
        
        # Print results
        print("\n" + output)
        
        # Show comparison if requested
        if args.compare:
            comparison = profiler.compare_with_previous(result)
            if comparison:
                print(f"\n📊 Comparison with Previous Run")
                print("-" * 40)
                exec_change = comparison['execution_time_change']
                print(f"⏱️ Execution Time: {exec_change['change_percent']:+.1f}% ({exec_change['direction']})")
                
                calls_change = comparison['function_calls_change']
                print(f"📞 Function Calls: {calls_change['change_percent']:+.1f}% ({calls_change['direction']})")
                
                print(f"📈 Overall Trend: {comparison['performance_trend']}")
                
                if comparison['recommendations']:
                    print(f"\n💡 Comparison Recommendations:")
                    for rec in comparison['recommendations']:
                        print(f"  • {rec}")
            else:
                print("\nℹ️ No previous runs found for comparison")
        
        # Save results if requested
        if args.save:
            with open(args.save, 'w') as f:
                if args.output_format == 'json':
                    json.dump(asdict(result), f, indent=2, default=str)
                else:
                    f.write(output)
            print(f"\n💾 Results saved to: {args.save}")
        
        return 0
        
    except KeyboardInterrupt:
        print("\n❌ Profiling interrupted by user")
        return 1
    except Exception as e:
        print(f"❌ Error: {e}")
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit(main())