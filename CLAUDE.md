# CLAUDE.md - WebScrape API Project Guide

## Project Overview

**webscrapeAPI** is a web scraping API service designed to provide reliable, scalable, and ethical web data extraction capabilities.

### Purpose
- Provide RESTful API endpoints for web scraping operations
- Handle rate limiting, retries, and error management
- Support multiple scraping strategies (DOM parsing, headless browsers, etc.)
- Enable data extraction, transformation, and delivery

---

## Codebase Structure

### Current State
This is a new repository. The recommended structure should follow this pattern:

```
webscrapeAPI/
├── src/
│   ├── api/              # API routes and controllers
│   ├── scrapers/         # Scraping logic and strategies
│   ├── services/         # Business logic layer
│   ├── models/           # Data models and schemas
│   ├── middleware/       # Express middleware
│   ├── utils/            # Utility functions
│   ├── config/           # Configuration files
│   └── index.ts          # Application entry point
├── tests/
│   ├── unit/             # Unit tests
│   ├── integration/      # Integration tests
│   └── fixtures/         # Test data and mocks
├── docs/                 # Additional documentation
├── scripts/              # Build and utility scripts
├── .github/              # GitHub workflows and templates
└── package.json          # Dependencies and scripts
```

---

## Technology Stack Recommendations

### Core Technologies
- **Runtime**: Node.js (v18+ recommended)
- **Language**: TypeScript (for type safety)
- **Framework**: Express.js or Fastify
- **Scraping Libraries**:
  - `cheerio` - Fast DOM parsing
  - `puppeteer` or `playwright` - Headless browser automation
  - `axios` - HTTP client
  - `jsdom` - DOM manipulation

### Supporting Libraries
- **Rate Limiting**: `bottleneck` or `p-queue`
- **Validation**: `zod` or `joi`
- **Logging**: `winston` or `pino`
- **Testing**: `jest` or `vitest`
- **API Documentation**: `swagger`/`openapi`

---

## Development Workflows

### Initial Setup
```bash
npm init -y
npm install express typescript @types/node @types/express
npm install -D ts-node nodemon jest @types/jest
npx tsc --init
```

### Git Workflow
- **Main Branch**: `main` or `master` (production-ready code)
- **Development**: Feature branches prefixed with type
  - `feature/` - New features
  - `fix/` - Bug fixes
  - `refactor/` - Code refactoring
  - `docs/` - Documentation updates
  - `test/` - Test additions/updates
- **Claude Branches**: Follow the pattern `claude/claude-md-*` for AI-assisted development

### Commit Conventions
Follow Conventional Commits specification:
- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation changes
- `style:` - Code style changes (formatting, etc.)
- `refactor:` - Code refactoring
- `test:` - Adding or updating tests
- `chore:` - Maintenance tasks

Example: `feat: add rate limiting middleware`

### Testing Strategy
- **Unit Tests**: Test individual functions and classes
- **Integration Tests**: Test API endpoints and service interactions
- **E2E Tests**: Test complete scraping workflows
- **Coverage Target**: Aim for 80%+ code coverage

### Code Quality
- Use ESLint for linting
- Use Prettier for code formatting
- Enable strict TypeScript mode
- Implement pre-commit hooks with `husky` and `lint-staged`

---

## Key Conventions

### File Naming
- **TypeScript files**: camelCase (e.g., `scraperService.ts`)
- **Test files**: Match source file with `.test.ts` or `.spec.ts`
- **Interfaces**: PascalCase with descriptive names (e.g., `ScraperConfig`)
- **Constants**: UPPER_SNAKE_CASE in dedicated files

### Code Style
- Use 2 spaces for indentation
- Prefer `const` over `let`, avoid `var`
- Use async/await over promises chains
- Implement proper error handling with custom error classes
- Add JSDoc comments for public APIs

### API Design Principles
- RESTful endpoint design
- Consistent response format:
```typescript
{
  success: boolean;
  data?: any;
  error?: {
    message: string;
    code: string;
  };
  metadata?: {
    timestamp: string;
    requestId: string;
  };
}
```

### Environment Variables
- Never commit sensitive data
- Use `.env` files (git-ignored)
- Provide `.env.example` with all required variables
- Validate environment variables on startup

### Error Handling
- Use custom error classes extending Error
- Implement global error handler middleware
- Log errors with appropriate severity levels
- Return user-friendly error messages (no stack traces in production)

### Security Best Practices
- Validate and sanitize all inputs
- Implement rate limiting per IP/API key
- Use CORS appropriately
- Implement authentication/authorization for API access
- Respect robots.txt and website terms of service
- Add User-Agent headers to requests
- Implement request timeouts

### Scraping Ethics
- Respect rate limits and robots.txt
- Implement polite crawling (delays between requests)
- Cache responses when appropriate
- Handle errors gracefully (don't spam failing endpoints)
- Provide clear attribution and purpose

---

## API Endpoints (Recommended Structure)

### Core Endpoints
```
POST   /api/v1/scrape          # Submit scraping job
GET    /api/v1/scrape/:id      # Get job status/results
DELETE /api/v1/scrape/:id      # Cancel job
GET    /api/v1/health          # Health check
GET    /api/v1/docs            # API documentation
```

### Request Schema
```typescript
interface ScrapeRequest {
  url: string;
  selectors?: Record<string, string>;
  options?: {
    waitFor?: number;
    javascript?: boolean;
    headers?: Record<string, string>;
  };
  format?: 'json' | 'html' | 'text';
}
```

---

## Configuration Management

### config/default.ts
```typescript
export default {
  server: {
    port: process.env.PORT || 3000,
    env: process.env.NODE_ENV || 'development',
  },
  scraper: {
    timeout: 30000,
    maxConcurrent: 5,
    retryAttempts: 3,
    userAgent: 'WebScrapeAPI/1.0',
  },
  rateLimit: {
    windowMs: 15 * 60 * 1000,
    max: 100,
  },
};
```

---

## Testing Guidelines

### Test Structure
```typescript
describe('ScraperService', () => {
  describe('scrape()', () => {
    it('should extract data from valid HTML', async () => {
      // Arrange
      const mockHtml = '<div class="title">Test</div>';

      // Act
      const result = await scraperService.scrape(mockHtml, {
        title: '.title',
      });

      // Assert
      expect(result.title).toBe('Test');
    });
  });
});
```

### Mocking External Dependencies
- Mock HTTP requests in tests (use `nock` or `msw`)
- Mock browser automation (provide test fixtures)
- Use dependency injection for testability

---

## Performance Considerations

### Optimization Strategies
- Implement caching layer (Redis recommended)
- Use connection pooling
- Implement queue system for heavy jobs (Bull, BullMQ)
- Consider worker threads for CPU-intensive parsing
- Monitor memory usage (avoid memory leaks in long-running scrapers)

### Monitoring
- Log request/response times
- Track error rates
- Monitor resource usage (CPU, memory, network)
- Set up alerts for critical failures

---

## Deployment

### Environment Setup
- **Development**: Local with hot-reload
- **Staging**: Mimic production environment
- **Production**: Containerized deployment (Docker recommended)

### Docker Considerations
```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY . .
RUN npm run build
CMD ["node", "dist/index.js"]
```

### Environment Variables Required
```
NODE_ENV=production
PORT=3000
LOG_LEVEL=info
API_KEY_SECRET=xxx
REDIS_URL=redis://...
DATABASE_URL=postgres://...
```

---

## Common Tasks for AI Assistants

### When Adding New Features
1. Create feature branch from main
2. Update or create relevant tests first (TDD approach)
3. Implement feature with proper error handling
4. Update API documentation
5. Run linter and tests
6. Commit with conventional commit message
7. Push to feature branch

### When Fixing Bugs
1. Write a failing test that reproduces the bug
2. Fix the bug
3. Verify the test passes
4. Check for similar issues in codebase
5. Commit with `fix:` prefix

### When Refactoring
1. Ensure comprehensive test coverage exists
2. Make incremental changes
3. Run tests after each change
4. Update documentation if interfaces change
5. Commit with `refactor:` prefix

### Before Committing
- [ ] Run linter: `npm run lint`
- [ ] Run tests: `npm test`
- [ ] Check TypeScript: `npm run type-check`
- [ ] Update documentation if needed
- [ ] Review changes for sensitive data

---

## Dependencies Management

### Regular Maintenance
- Keep dependencies updated (security patches)
- Review dependency licenses
- Minimize dependency footprint
- Pin versions in production

### Useful Scripts (package.json)
```json
{
  "scripts": {
    "dev": "nodemon src/index.ts",
    "build": "tsc",
    "start": "node dist/index.js",
    "test": "jest",
    "test:watch": "jest --watch",
    "test:coverage": "jest --coverage",
    "lint": "eslint src/**/*.ts",
    "lint:fix": "eslint src/**/*.ts --fix",
    "format": "prettier --write src/**/*.ts"
  }
}
```

---

## Troubleshooting Common Issues

### Scraping Failures
- **Issue**: 403 Forbidden
  - **Solution**: Update User-Agent, add headers, use proxies

- **Issue**: Timeout errors
  - **Solution**: Increase timeout, implement retries, check network

- **Issue**: Data not found
  - **Solution**: Verify selectors, check for dynamic content (use headless browser)

### Performance Issues
- **Issue**: High memory usage
  - **Solution**: Implement streaming, cleanup references, limit concurrent jobs

- **Issue**: Slow response times
  - **Solution**: Add caching, optimize selectors, use faster parsers

---

## Resources

### Documentation
- Express.js: https://expressjs.com/
- Cheerio: https://cheerio.js.org/
- Puppeteer: https://pptr.dev/
- Playwright: https://playwright.dev/

### Best Practices
- Web Scraping Ethics: https://www.scraperapi.com/blog/web-scraping-best-practices/
- API Design Guidelines: https://restfulapi.net/
- TypeScript Best Practices: https://www.typescriptlang.org/docs/handbook/

---

## Notes for AI Assistants

### Context Awareness
- Always check for existing patterns before creating new ones
- Maintain consistency with established code style
- Consider performance implications of changes
- Think about error cases and edge conditions

### Communication
- Ask for clarification when requirements are ambiguous
- Explain significant architectural decisions
- Highlight potential security or performance concerns
- Provide alternatives when multiple approaches are valid

### Code Quality
- Write self-documenting code with clear variable names
- Add comments for complex logic only
- Keep functions small and focused (single responsibility)
- Prefer composition over inheritance
- Use TypeScript types effectively (avoid `any`)

### Security Mindset
- Never log sensitive information
- Validate all external inputs
- Use parameterized queries (if using database)
- Implement proper authentication and authorization
- Keep dependencies updated

---

## Version History

- **v1.0** (2025-11-16): Initial CLAUDE.md created for new repository

---

## Contact & Support

For questions about this codebase or to report issues:
- Repository: datalabsolutionsuk/webscrapeAPI
- Create issues in GitHub issue tracker
- Follow contribution guidelines when submitting PRs

---

*This document should be updated as the project evolves. Keep it current to help AI assistants and developers understand the codebase effectively.*
