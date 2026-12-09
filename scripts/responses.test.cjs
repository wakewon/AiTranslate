const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { test } = require('node:test');
const { runInNewContext } = require('node:vm');

test('OpenAI Responses validation sends the prompt as a message item', () => {
  const source = readFileSync(join(__dirname, '..', 'main.js'), 'utf8');
  const requests = [];
  const bob = {
    $option: {
      format: 'openai_responses',
      baseURL: 'https://example.com',
      model: 'example-model',
      customUserPrompt: 'Translate $text to $targetLang',
    },
    $http: { request: request => requests.push(request) },
    $log: { info() {} },
  };

  runInNewContext(source, bob);
  bob.pluginValidate(() => {});

  assert.equal(requests.length, 1);
  assert.equal(requests[0].url, 'https://example.com/v1/responses');
  assert.deepEqual(JSON.parse(JSON.stringify(requests[0].body.input)), [
    {
      role: 'user',
      content: [{ type: 'input_text', text: 'Translate hello to Simplified Chinese' }],
    },
  ]);
});
