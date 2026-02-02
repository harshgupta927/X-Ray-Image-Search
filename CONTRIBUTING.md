# Contributing to X-Ray Image Search

Thank you for your interest in contributing to this project! This is an educational project for a Machine Learning assignment, but contributions are welcome.

## How to Contribute

### Reporting Issues

If you find a bug or have a suggestion:

1. Check if the issue already exists
2. Open a new issue with a clear description
3. Include steps to reproduce (for bugs)
4. Include expected vs actual behavior

### Code Contributions

1. **Fork the repository**
2. **Create a feature branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. **Make your changes**
4. **Test your changes**:
   ```bash
   python test_system.py
   ```
5. **Commit with clear messages**:
   ```bash
   git commit -m "Add: description of your changes"
   ```
6. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```
7. **Open a Pull Request**

## Development Guidelines

### Code Style

- Follow PEP 8 for Python code
- Use type hints where appropriate
- Add docstrings to all functions/classes
- Keep functions focused and small

### Testing

- Add tests for new features
- Ensure all tests pass before submitting PR
- Test on both CPU and GPU (if applicable)

### Documentation

- Update README.md if adding features
- Add comments for complex logic
- Update REPORT.md if changing architecture

## Areas for Contribution

### High Priority

- [ ] Add support for DICOM format
- [ ] Implement fine-tuning on medical datasets
- [ ] Add batch image upload
- [ ] Export search results to CSV/JSON

### Medium Priority

- [ ] Add more X-ray categories
- [ ] Implement query expansion
- [ ] Add explainability (attention maps)
- [ ] Improve UI/UX

### Low Priority

- [ ] Add user authentication
- [ ] Implement caching for faster searches
- [ ] Add API endpoints (REST API)
- [ ] Docker containerization

## Code Review Process

1. Maintainer will review your PR within 1-2 weeks
2. Address any requested changes
3. Once approved, PR will be merged

## Questions?

Open an issue or contact the maintainer.

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

**Thank you for helping improve this project!** 🙏
