# KhanaBanam API - Postman Test Collection Guide

## 📋 Overview

This guide provides comprehensive instructions for testing the KhanaBanam API using the provided Postman collection. The collection includes automated test scripts, environment variables, and comprehensive test coverage for all API endpoints.

## 🚀 Quick Start

### 1. Import Collection and Environment

1. **Import Collection:**
   - Open Postman
   - Click "Import" button
   - Select `POSTMAN_COLLECTION.json`
   - The collection will be imported with all test scripts

2. **Import Environment:**
   - Click "Import" button again
   - Select `POSTMAN_ENVIRONMENT.json`
   - Select the "KhanaBanam API Environment" from the environment dropdown

### 2. Configure Base URL

- The environment is pre-configured with `base_url: http://127.0.0.1:4000`
- If your Django server runs on a different port, update the `base_url` variable

### 3. Run Tests

1. **Individual Tests:**
   - Select any request in the collection
   - Click "Send" to execute the request
   - View test results in the "Test Results" tab

2. **Collection Runner:**
   - Click "Run collection" button
   - Select the "KhanaBanam API Collection"
   - Choose the "KhanaBanam API Environment"
   - Click "Run KhanaBanam API Collection"

## 📁 Collection Structure

### Authentication
- **Register User**: Creates a new user account
- **Login User**: Authenticates user and stores tokens
- **Refresh Token**: Refreshes expired access tokens

### Recipes
- **Get All Recipes**: Retrieves all recipes
- **Get Recipe by ID**: Retrieves a specific recipe
- **Create Recipe**: Creates a new recipe (requires authentication)
- **Update Recipe**: Updates an existing recipe (requires authentication)
- **Delete Recipe**: Deletes a recipe (requires authentication)

### Moods
- **Get All Moods**: Retrieves all mood categories
- **Create Mood**: Creates a new mood category

### Music
- **Get All Playlists**: Retrieves all music playlists
- **Create Playlist**: Creates a new playlist

## 🔧 Environment Variables

| Variable | Description | Auto-populated |
|----------|-------------|----------------|
| `base_url` | API base URL | No |
| `access_token` | JWT access token | Yes (Login) |
| `refresh_token` | JWT refresh token | Yes (Login) |
| `user_id` | Current user ID | Yes (Register) |
| `username` | Current username | Yes (Register) |
| `recipe_id` | Created recipe ID | Yes (Create Recipe) |
| `mood_id` | Created mood ID | Yes (Create Mood) |
| `playlist_id` | Created playlist ID | Yes (Create Playlist) |

## 🧪 Test Scripts

### Authentication Tests

#### Register User
```javascript
pm.test("Status code is 201", function () {
    pm.response.to.have.status(201);
});

pm.test("Response has required fields", function () {
    const responseJson = pm.response.json();
    pm.expect(responseJson).to.have.property('id');
    pm.expect(responseJson).to.have.property('username');
    pm.expect(responseJson).to.have.property('email');
});

// Auto-set environment variables
if (pm.response.code === 201) {
    const responseJson = pm.response.json();
    pm.environment.set('user_id', responseJson.id);
    pm.environment.set('username', responseJson.username);
}
```

#### Login User
```javascript
pm.test("Status code is 200", function () {
    pm.response.to.have.status(200);
});

pm.test("Response has access token", function () {
    const responseJson = pm.response.json();
    pm.expect(responseJson).to.have.property('access');
    pm.expect(responseJson.access).to.be.a('string');
});

// Auto-set tokens
if (pm.response.code === 200) {
    const responseJson = pm.response.json();
    pm.environment.set('access_token', responseJson.access);
    pm.environment.set('refresh_token', responseJson.refresh);
}
```

### Recipe Tests

#### Get All Recipes
```javascript
pm.test("Status code is 200", function () {
    pm.response.to.have.status(200);
});

pm.test("Response is an array", function () {
    const responseJson = pm.response.json();
    pm.expect(responseJson).to.be.an('array');
});

pm.test("Recipes have required fields", function () {
    const responseJson = pm.response.json();
    if (responseJson.length > 0) {
        const recipe = responseJson[0];
        pm.expect(recipe).to.have.property('id');
        pm.expect(recipe).to.have.property('title');
        pm.expect(recipe).to.have.property('ingredients');
    }
});
```

#### Create Recipe
```javascript
pm.test("Status code is 201", function () {
    pm.response.to.have.status(201);
});

pm.test("Recipe created successfully", function () {
    const responseJson = pm.response.json();
    pm.expect(responseJson).to.have.property('id');
    pm.expect(responseJson.title).to.eql('Test Recipe');
    pm.expect(responseJson.cook_time).to.eql(30);
});

// Auto-set recipe ID for subsequent tests
if (pm.response.code === 201) {
    const responseJson = pm.response.json();
    pm.environment.set('recipe_id', responseJson.id);
}
```

## 🔄 Test Flow

### Recommended Test Sequence

1. **Register User** → Creates test user account
2. **Login User** → Authenticates and gets tokens
3. **Get All Recipes** → Tests public recipe access
4. **Create Recipe** → Tests authenticated recipe creation
5. **Get Recipe by ID** → Tests individual recipe retrieval
6. **Update Recipe** → Tests recipe modification
7. **Delete Recipe** → Tests recipe deletion
8. **Get All Moods** → Tests mood categories
9. **Create Mood** → Tests mood creation
10. **Get All Playlists** → Tests music playlists
11. **Create Playlist** → Tests playlist creation

### Automated Token Management

The collection automatically:
- Stores access and refresh tokens after login
- Uses stored tokens for authenticated requests
- Refreshes tokens when needed

## 🐛 Troubleshooting

### Common Issues

1. **Connection Refused**
   - Ensure Django server is running on `http://127.0.0.1:4000`
   - Check if the port is correct in environment variables

2. **401 Unauthorized**
   - Run "Login User" request first to get valid tokens
   - Check if tokens are properly set in environment

3. **404 Not Found**
   - Verify API endpoints match your Django URL configuration
   - Check if the base URL is correct

4. **500 Internal Server Error**
   - Check Django server logs for detailed error messages
   - Verify database migrations are applied

### Debug Mode

Enable debug mode in Postman:
1. Go to Settings → General
2. Enable "Show response headers"
3. Enable "Show response size"
4. Enable "Show response time"

## 📊 Test Reports

### Viewing Test Results

1. **Individual Request Results:**
   - Click on any request
   - Go to "Test Results" tab
   - View passed/failed tests

2. **Collection Run Results:**
   - After running collection
   - View summary of all test results
   - Export results to JSON/HTML

### Test Metrics

The collection tracks:
- Response time
- Status codes
- Response size
- Test pass/fail rates
- Environment variable usage

## 🔒 Security Testing

### Authentication Tests

1. **Valid Token Tests:**
   - All authenticated endpoints work with valid tokens

2. **Invalid Token Tests:**
   - Endpoints return 401 with invalid tokens

3. **Missing Token Tests:**
   - Endpoints return 401 when no token provided

### Authorization Tests

1. **Owner Access:**
   - Users can only modify their own resources

2. **Public Access:**
   - Recipe listing is publicly accessible

3. **Admin Access:**
   - Admin-only endpoints require admin privileges

## 📈 Performance Testing

### Response Time Tests

```javascript
pm.test("Response time is less than 2000ms", function () {
    pm.expect(pm.response.responseTime).to.be.below(2000);
});
```

### Load Testing

For load testing, use Postman's Collection Runner with:
- Iterations: 100+
- Delay: 100ms
- Log responses: Disabled

## 🎯 Best Practices

1. **Test Order:**
   - Always run authentication tests first
   - Create resources before testing updates/deletes
   - Clean up test data after tests

2. **Environment Management:**
   - Use separate environments for different environments (dev, staging, prod)
   - Never commit sensitive tokens to version control

3. **Test Data:**
   - Use unique test data to avoid conflicts
   - Clean up test data after tests complete

4. **Error Handling:**
   - Test both success and error scenarios
   - Verify error messages are meaningful

## 📝 Customization

### Adding New Tests

1. **Create New Request:**
   - Add new request to appropriate folder
   - Set method, URL, headers, and body

2. **Add Test Script:**
   - Go to "Tests" tab
   - Add JavaScript test code
   - Use `pm.test()` for assertions

3. **Set Environment Variables:**
   - Use `pm.environment.set()` to store values
   - Use `{{variable_name}}` to reference values

### Modifying Existing Tests

1. **Update Test Scripts:**
   - Modify JavaScript code in "Tests" tab
   - Add new assertions as needed

2. **Update Request Data:**
   - Modify request body, headers, or URL
   - Update test expectations accordingly

## 🚀 CI/CD Integration

### Newman (Command Line)

```bash
# Install Newman
npm install -g newman

# Run collection
newman run POSTMAN_COLLECTION.json -e POSTMAN_ENVIRONMENT.json

# Run with report
newman run POSTMAN_COLLECTION.json -e POSTMAN_ENVIRONMENT.json --reporters cli,json --reporter-json-export results.json
```

### GitHub Actions

```yaml
name: API Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Install Newman
        run: npm install -g newman
      - name: Run API Tests
        run: newman run POSTMAN_COLLECTION.json -e POSTMAN_ENVIRONMENT.json
```

## 📞 Support

For issues with the test collection:
1. Check Django server logs
2. Verify environment variables
3. Ensure all dependencies are installed
4. Check API documentation for endpoint changes

---

**Happy Testing! 🧪✨** 