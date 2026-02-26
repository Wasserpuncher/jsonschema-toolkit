# JSON Schema Toolkit

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python 3.7+](https://img.shields.io/badge/python-3.7+-blue.svg)](https://www.python.org/downloads/)

Professional command-line toolkit for JSON Schema operations. Validate JSON data, generate realistic test data, and infer schemas from examples - all with a developer-friendly CLI.

## Features

- **🔍 Schema Validation**: Validate JSON data against JSON Schema (Draft 7 compatible)
- **🎲 Test Data Generation**: Generate realistic test data from schemas with proper type handling
- **🔮 Schema Inference**: Automatically infer schemas from example JSON data
- **🎨 Beautiful CLI**: Colored output with clear success/error messages
- **⚡ Fast & Lightweight**: Pure Python with no heavy dependencies
- **📋 Comprehensive Support**: Strings, numbers, arrays, objects, enums, patterns, and more

## Installation

### Quick Start

```bash
# Clone the repository
git clone https://github.com/Wasserpuncher/jsonschema-toolkit.git
cd jsonschema-toolkit

# Make executable (Unix/Linux/macOS)
chmod +x jsonschema_toolkit.py

# Run directly
./jsonschema_toolkit.py --help
```

### System-wide Installation (Optional)

```bash
# Copy to a directory in your PATH
sudo cp jsonschema_toolkit.py /usr/local/bin/jsonschema-toolkit

# Now use from anywhere
jsonschema-toolkit --help
```

## Usage

### Validate Data Against Schema

Validate your JSON data to ensure it meets schema requirements:

```bash
# Basic validation
python jsonschema_toolkit.py validate --schema schema.json --data data.json

# Short form
python jsonschema_toolkit.py validate -s schema.json -d data.json
```

**Example Output:**
```
✓ Validation successful: 'data.json' is valid against schema 'schema.json'
```

**Error Example:**
```
✗ Validation failed for 'data.json'

Errors:
  • root.email: Expected type 'string', got 'int'
  • root.age: Value 15 is less than minimum 18
  • root: Missing required property 'name'
```

### Generate Test Data from Schema

Create realistic test data matching your schema:

```bash
# Generate a single instance
python jsonschema_toolkit.py generate --schema schema.json

# Generate multiple instances
python jsonschema_toolkit.py generate --schema schema.json --count 5

# Save to file
python jsonschema_toolkit.py generate -s schema.json -c 10 -o test-data.json
```

**Example Schema:**
```json
{
  "type": "object",
  "properties": {
    "name": {"type": "string", "minLength": 3},
    "email": {"type": "string", "format": "email"},
    "age": {"type": "integer", "minimum": 18, "maximum": 100},
    "active": {"type": "boolean"}
  },
  "required": ["name", "email"]
}
```

**Generated Output:**
```json
{
  "name": "JxK9mPqR",
  "email": "user742@example.com",
  "age": 34,
  "active": true
}
```

### Infer Schema from Example Data

Automatically create schemas from your JSON examples:

```bash
# Print schema to stdout
python jsonschema_toolkit.py infer --data example.json

# Save schema to file
python jsonschema_toolkit.py infer -d example.json -o schema.json

# With custom title
python jsonschema_toolkit.py infer -d example.json -t "User Schema" -o user-schema.json
```

**Example Input Data:**
```json
{
  "username": "john_doe",
  "score": 95,
  "verified": true,
  "tags": ["developer", "python"]
}
```

**Inferred Schema:**
```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "Schema inferred from example.json",
  "type": "object",
  "properties": {
    "username": {"type": "string", "minLength": 1},
    "score": {"type": "integer"},
    "verified": {"type": "boolean"},
    "tags": {
      "type": "array",
      "items": {"type": "string", "minLength": 1},
      "minItems": 0
    }
  },
  "required": ["username", "score", "verified", "tags"]
}
```

## Supported Schema Features

### Type Validation
- `string`, `number`, `integer`, `boolean`, `array`, `object`, `null`

### String Constraints
- `minLength`, `maxLength`
- `pattern` (regex)
- `format` (email, uri, date, date-time, uuid)
- `enum`

### Numeric Constraints
- `minimum`, `maximum`
- `multipleOf`

### Array Constraints
- `minItems`, `maxItems`
- `uniqueItems`
- `items` (uniform array schemas)

### Object Constraints
- `properties`
- `required`
- `additionalProperties`
- `minProperties`, `maxProperties`

### Advanced Features
- `enum` (allowed values)
- `const` (constant values)

## Use Cases

### API Development
```bash
# Validate API request bodies
python jsonschema_toolkit.py validate -s api-schema.json -d request.json

# Generate test API requests
python jsonschema_toolkit.py generate -s api-schema.json -c 20 -o test-requests.json
```

### Configuration Files
```bash
# Infer schema from working config
python jsonschema_toolkit.py infer -d config.json -o config-schema.json

# Validate new configs
python jsonschema_toolkit.py validate -s config-schema.json -d new-config.json
```

### Testing & QA
```bash
# Generate diverse test datasets
python jsonschema_toolkit.py generate -s user-schema.json -c 100 -o test-users.json

# Validate test data integrity
python jsonschema_toolkit.py validate -s schema.json -d test-data.json
```

## Examples

### Complete Workflow Example

```bash
# 1. Start with example data
echo '{
  "product": "Laptop",
  "price": 999.99,
  "inStock": true,
  "tags": ["electronics", "computers"]
}' > example.json

# 2. Infer schema
python jsonschema_toolkit.py infer -d example.json -o product-schema.json

# 3. Generate test products
python jsonschema_toolkit.py generate -s product-schema.json -c 5 -o test-products.json

# 4. Validate generated data
python jsonschema_toolkit.py validate -s product-schema.json -d test-products.json
```

## Requirements

- Python 3.7 or higher
- No external dependencies (uses only standard library)

## Contributing

Contributions are welcome! Feel free to:

- Report bugs
- Suggest new features
- Submit pull requests
- Improve documentation

## License

MIT License - see LICENSE file for details

## Author

Created by [Wasserpuncher](https://github.com/Wasserpuncher)

## Roadmap

Planned features for future releases:

- [ ] JSON Schema Draft 2020-12 full support
- [ ] Remote schema references (`$ref`)
- [ ] Schema composition (`allOf`, `anyOf`, `oneOf`)
- [ ] Custom format validators
- [ ] Batch validation of multiple files
- [ ] Schema diff/comparison tool
- [ ] Interactive schema builder
- [ ] YAML support

---

**Made with ❤️ for developers who work with JSON Schema**
