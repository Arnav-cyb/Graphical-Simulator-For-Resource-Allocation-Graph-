# TODO for Visual RAG Simulator Improvements

## 1. Add Input Validation
- [x] Validate node IDs (must start with 'P' or 'R' followed by digits)
- [x] Check for existing nodes before adding; prevent duplicates
- [x] Ensure processes/resources exist before allocating/requesting edges
- [x] Clear entry fields after successful actions

## 2. Enhance Deadlock Detection and Visualization
- [x] Highlight deadlock cycle edges in red on the graph
- [ ] Improve cycle display (show in graph legend or overlay)

## 3. Improve Text Parser
- [x] Make parser more flexible (handle synonyms like "assigned to" for "allocated to")
- [x] Add error feedback if parsing fails

## 4. Add Removal Features
- [x] Add buttons to remove selected processes/resources
- [ ] Add option to remove edges (via list selection)

## 5. UI/UX Improvements
- [ ] Make left panel resizable or adaptive
- [ ] Add tooltips for buttons
- [ ] Display status messages (e.g., "Node added successfully")
- [x] Add "Save Graph" feature to export graph image or data

## 6. Error Handling and Robustness
- [x] Wrap operations in try-except for graph errors
- [x] Prevent actions if graph is empty where inappropriate

## 7. Testing
- [x] Run app to verify no syntax errors
- [ ] Test basic functionality (add nodes, allocate, detect deadlock, parse text)
- [ ] Verify visualization improvements
