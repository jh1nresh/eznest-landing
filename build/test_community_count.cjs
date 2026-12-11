const assert = require('node:assert/strict');
const {test} = require('node:test');
const handler = require('../api/community-count');
function reply() { return {headers:{},setHeader(k,v){this.headers[k]=v},status(n){this.code=n;return this},json(value){this.value=value;return this}}; }
test('proxy serves only aggregate, forwards no visitor information',async t=>{
  t.mock.method(global,'fetch',async(url,options)=>{
    assert.equal(url,'https://output.jeezlabs.io/api/community/eznest');
    assert.deepEqual(options.headers,{Accept:'application/json'});
    return Response.json({completedNests:123,installationId:'private'});
  });
  const result=await handler({method:'GET',headers:{cookie:'private'}},reply());
  assert.equal(result.code,200); assert.deepEqual(result.value,{completedNests:123});
});
test('failure and malformed values do not become false zeros',async t=>{
  for(const body of [{}, {completedNests:-1}, {completedNests:'100'}, {completedNests:2.5}]){
    t.mock.method(global,'fetch',async()=>Response.json(body));
    assert.equal((await handler({method:'GET'},reply())).code,503);
    t.mock.restoreAll();
  }
  t.mock.method(global,'fetch',async()=>{throw Error('offline')});
  assert.equal((await handler({method:'GET'},reply())).code,503);
  assert.equal((await handler({method:'POST'},reply())).code,405);
});
