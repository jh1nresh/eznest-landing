// Development-only extraction of OUTPUT's own artwork components and story data.
// The website ships plain HTML/CSS/JS; React is not a runtime dependency.
const fs = require('node:fs');
const path = require('node:path');
const modules = process.env.OUTPUT_NODE_MODULES;
if (!modules) throw new Error('Set OUTPUT_NODE_MODULES to a checkout with React and esbuild installed.');
const esbuild = require(path.join(modules, 'esbuild'));
const React = require(path.join(modules, 'react'));
const { renderToStaticMarkup } = require(path.join(modules, 'react-dom/server'));
const dir = __dirname;
esbuild.buildSync({
  stdin: { contents: "export {MachineIllustration} from './machine-illustration'; export * from './landing-demo';", resolveDir: dir, loader: 'tsx' },
  bundle: true, platform: 'node', format: 'cjs', jsx: 'automatic', nodePaths: [modules],
  external: ['react', 'react/jsx-runtime'], write: true, outfile: path.join(dir, 'compiled.cjs'),
});
// The adapted source uses stable plain class names in the static iframe.
const {MachineIllustration, demoJobs, machineNames, storyDurations} = require('./compiled.cjs');
const drawings = {};
for (const kind of Object.keys(machineNames)) {
  for (const working of [false, true]) {
    drawings[`${kind}-${working}`] = renderToStaticMarkup(React.createElement(MachineIllustration, {kind, working, running: true, className: 'equipment'}))
      .replaceAll('/illustrations/', 'output-art/');
  }
}
fs.writeFileSync(path.join(dir, '../src/output-network-data.js'), '// Static rendering of OUTPUT machine illustrations and example jobs. See figures/output-source/README.md.\nconst outputDemo = ' + JSON.stringify({demoJobs, machineNames, storyDurations, drawings}) + ';\n');
