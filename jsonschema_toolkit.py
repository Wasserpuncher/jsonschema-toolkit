#!/usr/bin/env python3
"""
JSON Schema Toolkit - Professional CLI for JSON Schema operations

Features:
- Validate JSON files against schemas
- Generate test data from schemas
- Infer schemas from JSON examples
- Support for JSON Schema Draft 7 and Draft 2020-12
"""

import json
import argparse
import sys
from typing import Any, Dict, List, Optional
from pathlib import Path
import random
import string
from datetime import datetime, timedelta


class Colors:
    """ANSI color codes for terminal output"""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    BOLD = '\033[1m'
    END = '\033[0m'


class SchemaValidator:
    """Validates JSON data against JSON Schema"""
    
    def __init__(self, schema: Dict[str, Any]):
        self.schema = schema
        self.errors: List[str] = []
    
    def validate(self, data: Any, path: str = "root") -> bool:
        """Validate data against schema"""
        self.errors = []
        return self._validate_value(data, self.schema, path)
    
    def _validate_value(self, data: Any, schema: Dict[str, Any], path: str) -> bool:
        """Recursively validate a value"""
        valid = True
        
        # Type validation
        if "type" in schema:
            expected_type = schema["type"]
            if not self._check_type(data, expected_type):
                self.errors.append(f"{path}: Expected type '{expected_type}', got '{type(data).__name__}'")
                valid = False
                return valid
        
        # String validations
        if isinstance(data, str):
            if "minLength" in schema and len(data) < schema["minLength"]:
                self.errors.append(f"{path}: String length {len(data)} is less than minimum {schema['minLength']}")
                valid = False
            if "maxLength" in schema and len(data) > schema["maxLength"]:
                self.errors.append(f"{path}: String length {len(data)} exceeds maximum {schema['maxLength']}")
                valid = False
            if "pattern" in schema:
                import re
                if not re.match(schema["pattern"], data):
                    self.errors.append(f"{path}: String does not match pattern '{schema['pattern']}'")
                    valid = False
            if "enum" in schema and data not in schema["enum"]:
                self.errors.append(f"{path}: Value '{data}' not in allowed values {schema['enum']}")
                valid = False
        
        # Number validations
        if isinstance(data, (int, float)) and not isinstance(data, bool):
            if "minimum" in schema and data < schema["minimum"]:
                self.errors.append(f"{path}: Value {data} is less than minimum {schema['minimum']}")
                valid = False
            if "maximum" in schema and data > schema["maximum"]:
                self.errors.append(f"{path}: Value {data} exceeds maximum {schema['maximum']}")
                valid = False
            if "multipleOf" in schema and data % schema["multipleOf"] != 0:
                self.errors.append(f"{path}: Value {data} is not a multiple of {schema['multipleOf']}")
                valid = False
        
        # Array validations
        if isinstance(data, list):
            if "minItems" in schema and len(data) < schema["minItems"]:
                self.errors.append(f"{path}: Array has {len(data)} items, minimum is {schema['minItems']}")
                valid = False
            if "maxItems" in schema and len(data) > schema["maxItems"]:
                self.errors.append(f"{path}: Array has {len(data)} items, maximum is {schema['maxItems']}")
                valid = False
            if "uniqueItems" in schema and schema["uniqueItems"]:
                if len(data) != len(set(json.dumps(x, sort_keys=True) for x in data)):
                    self.errors.append(f"{path}: Array items must be unique")
                    valid = False
            if "items" in schema:
                for i, item in enumerate(data):
                    if not self._validate_value(item, schema["items"], f"{path}[{i}]"):
                        valid = False
        
        # Object validations
        if isinstance(data, dict):
            # Required properties
            if "required" in schema:
                for req_prop in schema["required"]:
                    if req_prop not in data:
                        self.errors.append(f"{path}: Missing required property '{req_prop}'")
                        valid = False
            
            # Properties validation
            if "properties" in schema:
                for prop_name, prop_value in data.items():
                    if prop_name in schema["properties"]:
                        if not self._validate_value(prop_value, schema["properties"][prop_name], f"{path}.{prop_name}"):
                            valid = False
                    elif schema.get("additionalProperties") == False:
                        self.errors.append(f"{path}: Additional property '{prop_name}' not allowed")
                        valid = False
            
            # Min/max properties
            if "minProperties" in schema and len(data) < schema["minProperties"]:
                self.errors.append(f"{path}: Object has {len(data)} properties, minimum is {schema['minProperties']}")
                valid = False
            if "maxProperties" in schema and len(data) > schema["maxProperties"]:
                self.errors.append(f"{path}: Object has {len(data)} properties, maximum is {schema['maxProperties']}")
                valid = False
        
        return valid
    
    def _check_type(self, data: Any, expected_type: str) -> bool:
        """Check if data matches expected JSON Schema type"""
        type_map = {
            "string": str,
            "number": (int, float),
            "integer": int,
            "boolean": bool,
            "array": list,
            "object": dict,
            "null": type(None)
        }
        
        if isinstance(data, bool) and expected_type in ("integer", "number"):
            return False
        if expected_type in type_map:
            return isinstance(data, type_map[expected_type])
        return False


class DataGenerator:
    """Generates test data from JSON Schema"""
    
    def __init__(self, schema: Dict[str, Any]):
        self.schema = schema
    
    def generate(self) -> Any:
        """Generate data matching the schema"""
        return self._generate_value(self.schema)
    
    def _generate_value(self, schema: Dict[str, Any]) -> Any:
        """Generate a value based on schema definition"""
        if "enum" in schema:
            return random.choice(schema["enum"])
        
        if "const" in schema:
            return schema["const"]
        
        schema_type = schema.get("type", "string")
        
        if schema_type == "string":
            return self._generate_string(schema)
        elif schema_type == "number":
            return self._generate_number(schema, False)
        elif schema_type == "integer":
            return self._generate_number(schema, True)
        elif schema_type == "boolean":
            return random.choice([True, False])
        elif schema_type == "array":
            return self._generate_array(schema)
        elif schema_type == "object":
            return self._generate_object(schema)
        elif schema_type == "null":
            return None
        
        return None
    
    def _generate_string(self, schema: Dict[str, Any]) -> str:
        """Generate a string value"""
        min_length = schema.get("minLength", 5)
        max_length = schema.get("maxLength", 20)
        length = random.randint(min_length, min(max_length, 50))
        
        if "format" in schema:
            fmt = schema["format"]
            if fmt == "email":
                return f"user{random.randint(1, 999)}@example.com"
            elif fmt == "uri":
                return f"https://example.com/path/{random.randint(1, 999)}"
            elif fmt == "date":
                date = datetime.now() - timedelta(days=random.randint(0, 365))
                return date.strftime("%Y-%m-%d")
            elif fmt == "date-time":
                date = datetime.now() - timedelta(days=random.randint(0, 365))
                return date.isoformat()
            elif fmt == "uuid":
                return f"{random.randint(0, 0xFFFFFFFF):08x}-{random.randint(0, 0xFFFF):04x}-4{random.randint(0, 0xFFF):03x}-{random.randint(0, 0xFFFF):04x}-{random.randint(0, 0xFFFFFFFFFFFF):012x}"
        
        return ''.join(random.choices(string.ascii_letters + string.digits, k=length))
    
    def _generate_number(self, schema: Dict[str, Any], integer: bool) -> float:
        """Generate a numeric value"""
        minimum = schema.get("minimum", 0)
        maximum = schema.get("maximum", 100)
        
        if integer:
            return random.randint(int(minimum), int(maximum))
        else:
            return round(random.uniform(minimum, maximum), 2)
    
    def _generate_array(self, schema: Dict[str, Any]) -> List[Any]:
        """Generate an array"""
        min_items = schema.get("minItems", 1)
        max_items = schema.get("maxItems", 5)
        count = random.randint(min_items, min(max_items, 10))
        
        if "items" in schema:
            items = [self._generate_value(schema["items"]) for _ in range(count)]
            if schema.get("uniqueItems"):
                items = list(set(json.dumps(x, sort_keys=True) for x in items))
                items = [json.loads(x) for x in items]
            return items
        
        return []
    
    def _generate_object(self, schema: Dict[str, Any]) -> Dict[str, Any]:
        """Generate an object"""
        obj = {}
        
        if "properties" in schema:
            required = schema.get("required", [])
            
            # Always include required properties
            for prop_name in required:
                if prop_name in schema["properties"]:
                    obj[prop_name] = self._generate_value(schema["properties"][prop_name])
            
            # Optionally include other properties
            for prop_name, prop_schema in schema["properties"].items():
                if prop_name not in required and random.random() > 0.3:
                    obj[prop_name] = self._generate_value(prop_schema)
        
        return obj


class SchemaInferrer:
    """Infers JSON Schema from example data"""
    
    def infer(self, data: Any) -> Dict[str, Any]:
        """Infer schema from data"""
        return self._infer_value(data)
    
    def _infer_value(self, data: Any) -> Dict[str, Any]:
        """Infer schema for a value"""
        if data is None:
            return {"type": "null"}
        
        if isinstance(data, bool):
            return {"type": "boolean"}
        
        if isinstance(data, int):
            return {"type": "integer"}
        
        if isinstance(data, float):
            return {"type": "number"}
        
        if isinstance(data, str):
            schema = {"type": "string"}
            if len(data) > 0:
                schema["minLength"] = 1
            return schema
        
        if isinstance(data, list):
            schema: Dict[str, Any] = {"type": "array"}
            if len(data) > 0:
                # Infer items schema from first element
                schema["items"] = self._infer_value(data[0])
                schema["minItems"] = 0
            return schema
        
        if isinstance(data, dict):
            schema: Dict[str, Any] = {
                "type": "object",
                "properties": {},
                "required": []
            }
            
            for key, value in data.items():
                schema["properties"][key] = self._infer_value(value)
                schema["required"].append(key)
            
            return schema
        
        return {}


def print_success(message: str):
    """Print success message"""
    print(f"{Colors.GREEN}✓{Colors.END} {message}")


def print_error(message: str):
    """Print error message"""
    print(f"{Colors.RED}✗{Colors.END} {message}", file=sys.stderr)


def print_info(message: str):
    """Print info message"""
    print(f"{Colors.BLUE}ℹ{Colors.END} {message}")


def validate_command(args):
    """Handle validate command"""
    try:
        # Load schema
        with open(args.schema, 'r') as f:
            schema = json.load(f)
        
        # Load data
        with open(args.data, 'r') as f:
            data = json.load(f)
        
        # Validate
        validator = SchemaValidator(schema)
        if validator.validate(data):
            print_success(f"Validation successful: '{args.data}' is valid against schema '{args.schema}'")
            return 0
        else:
            print_error(f"Validation failed for '{args.data}'")
            print(f"\n{Colors.BOLD}Errors:{Colors.END}")
            for error in validator.errors:
                print(f"  {Colors.RED}•{Colors.END} {error}")
            return 1
    
    except FileNotFoundError as e:
        print_error(f"File not found: {e.filename}")
        return 1
    except json.JSONDecodeError as e:
        print_error(f"Invalid JSON: {e.msg} at line {e.lineno}, column {e.colno}")
        return 1
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return 1


def generate_command(args):
    """Handle generate command"""
    try:
        # Load schema
        with open(args.schema, 'r') as f:
            schema = json.load(f)
        
        # Generate data
        generator = DataGenerator(schema)
        
        results = []
        for i in range(args.count):
            results.append(generator.generate())
        
        # Output
        if args.count == 1:
            output = results[0]
        else:
            output = results
        
        output_json = json.dumps(output, indent=2)
        
        if args.output:
            with open(args.output, 'w') as f:
                f.write(output_json)
            print_success(f"Generated {args.count} test data instance(s) to '{args.output}'")
        else:
            print(output_json)
            print_info(f"Generated {args.count} test data instance(s)")
        
        return 0
    
    except FileNotFoundError as e:
        print_error(f"File not found: {e.filename}")
        return 1
    except json.JSONDecodeError as e:
        print_error(f"Invalid JSON: {e.msg} at line {e.lineno}, column {e.colno}")
        return 1
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return 1


def infer_command(args):
    """Handle infer command"""
    try:
        # Load data
        with open(args.data, 'r') as f:
            data = json.load(f)
        
        # Infer schema
        inferrer = SchemaInferrer()
        schema = inferrer.infer(data)
        
        # Add metadata
        schema["$schema"] = "http://json-schema.org/draft-07/schema#"
        schema["title"] = args.title or f"Schema inferred from {Path(args.data).name}"
        
        output_json = json.dumps(schema, indent=2)
        
        if args.output:
            with open(args.output, 'w') as f:
                f.write(output_json)
            print_success(f"Schema inferred and saved to '{args.output}'")
        else:
            print(output_json)
            print_info(f"Schema inferred from '{args.data}'")
        
        return 0
    
    except FileNotFoundError as e:
        print_error(f"File not found: {e.filename}")
        return 1
    except json.JSONDecodeError as e:
        print_error(f"Invalid JSON: {e.msg} at line {e.lineno}, column {e.colno}")
        return 1
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return 1


def main():
    parser = argparse.ArgumentParser(
        description="JSON Schema Toolkit - Professional CLI for JSON Schema operations",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Validate data against schema
  %(prog)s validate --schema schema.json --data data.json
  
  # Generate test data from schema
  %(prog)s generate --schema schema.json --count 3 --output test-data.json
  
  # Infer schema from example data
  %(prog)s infer --data example.json --output inferred-schema.json
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Validate command
    validate_parser = subparsers.add_parser('validate', help='Validate JSON data against a schema')
    validate_parser.add_argument('--schema', '-s', required=True, help='Path to JSON Schema file')
    validate_parser.add_argument('--data', '-d', required=True, help='Path to JSON data file to validate')
    
    # Generate command
    generate_parser = subparsers.add_parser('generate', help='Generate test data from a schema')
    generate_parser.add_argument('--schema', '-s', required=True, help='Path to JSON Schema file')
    generate_parser.add_argument('--count', '-c', type=int, default=1, help='Number of instances to generate (default: 1)')
    generate_parser.add_argument('--output', '-o', help='Output file (prints to stdout if not specified)')
    
    # Infer command
    infer_parser = subparsers.add_parser('infer', help='Infer schema from example JSON data')
    infer_parser.add_argument('--data', '-d', required=True, help='Path to example JSON data file')
    infer_parser.add_argument('--output', '-o', help='Output schema file (prints to stdout if not specified)')
    infer_parser.add_argument('--title', '-t', help='Schema title')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    if args.command == 'validate':
        return validate_command(args)
    elif args.command == 'generate':
        return generate_command(args)
    elif args.command == 'infer':
        return infer_command(args)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
