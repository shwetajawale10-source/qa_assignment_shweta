#!/usr/bin/env python3
import argparse
import sys

# This function reads the SIP request file
def read_file(file_path):
    # Try to open and read the file
    try:
        file = open(file_path, 'r')
        content = file.read()
        file.close()
        return content
    except FileNotFoundError:
        print(f"Error: File '{file_path}' not found.")
        sys.exit(1)
    except Exception as e:
        print(f"Error reading file: {e}")
        sys.exit(1)


# This function parses the SIP request and extracts method, request-uri, headers, and body
def parse_sip_request(content):
    # Split the content into lines
    lines = content.split('\n')
    
    # The first line is the request line (e.g., "INVITE sip:bob@biloxi.com SIP/2.0")
    first_line = lines[0]
    request_line = first_line.strip()
    
    # Split the request line to get method and request-uri
    # Example: "INVITE sip:bob@biloxi.com SIP/2.0" -> ["INVITE", "sip:bob@biloxi.com", "SIP/2.0"]
    parts = request_line.split(' ')
    method = parts[0]  # First part is the method (INVITE, etc.)
    
    # Get the request-uri (second part)
    if len(parts) > 1:
        request_uri = parts[1]
    else:
        request_uri = ""
    
    # Find the empty line that separates headers from body
    empty_line_index = -1
    for i in range(len(lines)):
        line = lines[i]
        if line.strip() == "":
            empty_line_index = i
            break
    
    # Parse headers (lines between first line and empty line)
    headers = {}  # Dictionary to store headers (lowercase key -> value)
    header_names = {}  # Dictionary to store original header names (lowercase key -> original name)
    
    # Start from line 1 (skip line 0 which is the request line)
    start_line = 1
    if empty_line_index > 0:
        end_line = empty_line_index
    else:
        end_line = len(lines)
    
    # Go through each line and extract headers
    for i in range(start_line, end_line):
        line = lines[i].strip()
        if line == "":
            break
        
        # Check if line has a colon (header format: "Header-Name: value")
        if ':' in line:
            # Find the position of colon
            colon_pos = line.index(':')
            # Everything before colon is header name
            header_name = line[0:colon_pos].strip()
            # Everything after colon is header value
            header_value = line[colon_pos + 1:].strip()
            # Convert header name to lowercase for case-insensitive matching
            header_key = header_name.lower()
            # Store in dictionaries
            headers[header_key] = header_value
            header_names[header_key] = header_name
    
    # Get the body (everything after the empty line)
    body = ""
    if empty_line_index > 0 and empty_line_index < len(lines) - 1:
        # Get all lines after the empty line
        body_lines = []
        for i in range(empty_line_index + 1, len(lines)):
            body_lines.append(lines[i])
        # Join all body lines with newline
        body = '\n'.join(body_lines).strip()
    
    return method, request_uri, headers, body, header_names


# This function prints the parsed SIP request in the required format
def print_request(method, request_uri, headers, body, header_names):
    print("The given SIP message is a request with:")
    print(f"request-uri: {request_uri}")
    print(f"method: {method}")
    print("headers:")
    # Print each header
    for header_key in headers:
        header_value = headers[header_key]
        original_name = header_names[header_key]
        print(f"   {original_name}: {header_value}")
    print("and body:")
    print(f"   {body}")


# This function checks if a header exists in the SIP request
def check_header_exists(headers, header_name, header_names):
    # Convert the header name to lowercase for case-insensitive matching
    header_name_lower = header_name.lower()
    
    # Check if header exists in our headers dictionary
    if header_name_lower in headers:
        # Header exists, get its value and original name
        header_value = headers[header_name_lower]
        original_name = header_names[header_name_lower]
        print(f"The header '{original_name}' exists with value: {header_value}")
    else:
        # Header does not exist
        print(f"The header '{header_name}' does not exist.")


# This function validates the SIP request according to RFC3261
def validate_request(method, request_uri, headers):
    errors = []  # List to store all errors found
    
    # Check required headers according to RFC3261 Section 8.1.1
    # These headers must be present in every SIP request
    required_headers = {
        'call-id': 'Call ID',
        'cseq': 'CSeq',
        'via': 'Via',
        'to': 'To',
        'from': 'From'
    }
    
    # Check each required header
    for header_key in required_headers:
        header_display_name = required_headers[header_key]
        if header_key not in headers:
            error_msg = f'The "{header_display_name}" header is missing, as required by "RFC3261 Section 8.1.1"'
            errors.append(error_msg)
    
    # Check Request-URI according to RFC3261 Section 8.1.1.1
    if request_uri == "" or request_uri.strip() == "":
        error_msg = 'The request-uri is missing, as required by "RFC3261 Section 8.1.1.1"'
        errors.append(error_msg)
    
    # Check To header according to RFC3261 Section 8.1.1.2
    if 'to' in headers:
        to_value = headers['to']
        if to_value == "" or to_value.strip() == "":
            error_msg = 'The "To" header is invalid, as required by "RFC3261 Section 8.1.1.2"'
            errors.append(error_msg)
    
    # Check From header according to RFC3261 Section 8.1.1.3
    if 'from' in headers:
        from_value = headers['from']
        if from_value == "" or from_value.strip() == "":
            error_msg = 'The "From" header is invalid, as required by "RFC3261 Section 8.1.1.3"'
            errors.append(error_msg)
    
    # Print results
    if len(errors) > 0:
        # There are errors, print them
        print("The verification of the request failed due to the following reason(s):")
        for error in errors:
            print(f"Error: {error}")
    else:
        # No errors found
        print("The request has been verified and no issues were found.")


# Main function that runs when the program starts
def main():
    # Set up command line argument parser
    parser = argparse.ArgumentParser(description='Parse SIP request files')
    parser.add_argument('-p', '--print', action='store_true', help='Print parsed SIP request')
    parser.add_argument('-e', '--exists', type=str, help='Check if header exists')
    parser.add_argument('-v', '--validate', action='store_true', help='Validate SIP request')
    parser.add_argument('file_path', help='Path to SIP request file')
    
    # Parse the command line arguments
    args = parser.parse_args()
    
    # Read the SIP request file
    content = read_file(args.file_path)
    
    # Parse the SIP request to extract its parts
    method, request_uri, headers, body, header_names = parse_sip_request(content)
    
    # Check which option was chosen and call the appropriate function
    if args.print:
        # User wants to print the parsed request
        print_request(method, request_uri, headers, body, header_names)
    elif args.exists:
        # User wants to check if a header exists
        check_header_exists(headers, args.exists, header_names)
    elif args.validate:
        # User wants to validate the request
        validate_request(method, request_uri, headers)
    else:
        # No option was provided
        print("Error: Please specify an option (-p, -e, or -v)")
        sys.exit(1)


# This runs the main function when the script is executed
if __name__ == '__main__':
    main()
