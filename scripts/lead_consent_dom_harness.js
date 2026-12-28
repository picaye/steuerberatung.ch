#!/usr/bin/env node
/* Execute assets/app.js against a small browser-like DOM fixture (t_89d081e5).
 * Input on stdin: {lang: string, forms: [parsed HTML form nodes]}.
 * Output on stdout: serialized consent controls. No external dependencies.
 */
"use strict";
const fs = require("fs");
const vm = require("vm");
const path = require("path");

class DomNode {
  constructor(tag, attrs) {
    this.tag = tag;
    this.attrs = Object.assign({}, attrs);
    this.children = [];
    this._text = "";
    this.parentNode = null;
    this.style = {};
    this.className = this.attrs.class || "";
    this.name = this.attrs.name || "";
    this.value = this.attrs.value || "";
    this.required = this.attrs.required === "" || this.attrs.required === "true";
    this.type = this.attrs.type || "";
    this._listeners = {};
  }
  setAttribute(name, value) {
    this.attrs[name] = String(value);
    if (name === "class") this.className = String(value);
    if (name === "name") this.name = String(value);
    if (name === "required") this.required = true;
    if (name === "type") this.type = String(value);
  }
  getAttribute(name) { return Object.prototype.hasOwnProperty.call(this.attrs, name) ? this.attrs[name] : null; }
  appendChild(child) {
    child.parentNode = this;
    this.children.push(child);
    return child;
  }
  insertBefore(child, reference) {
    const index = this.children.indexOf(reference);
    if (index < 0) throw new Error("insertBefore: reference is not a child");
    child.parentNode = this;
    this.children.splice(index, 0, child);
    return child;
  }
  removeChild(child) {
    const index = this.children.indexOf(child);
    if (index < 0) throw new Error("removeChild: child is not present");
    this.children.splice(index, 1);
    child.parentNode = null;
    return child;
  }
  replaceChild(next, old) {
    const index = this.children.indexOf(old);
    if (index < 0) throw new Error("replaceChild: old child is not present");
    this.children[index] = next;
    next.parentNode = this;
    old.parentNode = null;
    return old;
  }
  get textContent() {
    return this._text + this.children.map((n) => n.textContent).join("");
  }
  set textContent(value) {
    this.children = [];
    this._text = String(value);
  }
  querySelector(selector) { return queryAll(this, selector)[0] || null; }
  querySelectorAll(selector) { return queryAll(this, selector); }
  closest(selector) {
    let node = this;
    while (node && node.tag !== selector) node = node.parentNode;
    return node;
  }
  addEventListener(type, handler) {
    if (!this._listeners[type]) this._listeners[type] = [];
    this._listeners[type].push(handler);
  }
  reset() {}
}

function matches(node, selector) {
  if (selector.startsWith("#")) return node.attrs.id === selector.slice(1);
  if (selector.startsWith("[")) {
    const match = selector.match(/^\[([\w-]+)(?:=([^\]]+))?\]$/);
    if (!match) return false;
    const value = node.name && match[1] === "name" ? node.name : node.attrs[match[1]];
    return match[2] === undefined ? value !== undefined && value !== "" : value === match[2];
  }
  const classMatch = selector.match(/^([a-zA-Z][\w-]*)?\.([\w-]+)$/);
  if (classMatch) {
    if (classMatch[1] && node.tag !== classMatch[1]) return false;
    return (node.className || "").split(/\s+/).indexOf(classMatch[2]) >= 0;
  }
  const attrMatch = selector.match(/^([a-zA-Z][\w-]*)\[([\w-]+)=([^\]]+)\]$/);
  if (attrMatch) {
    if (node.tag !== attrMatch[1]) return false;
    const value = attrMatch[2] === "name" ? node.name : node.attrs[attrMatch[2]];
    return value === attrMatch[3];
  }
  return node.tag === selector;
}

function collect(node, selector, output) {
  for (const child of node.children) {
    if (matches(child, selector)) output.push(child);
    collect(child, selector, output);
  }
  return output;
}

function queryAll(node, selector) {
  const parts = String(selector).split(",").map((part) => part.trim()).filter(Boolean);
  if (node && node.__roots) {
    const output = [];
    for (const root of node.__roots) collect(root, parts.join(","), output);
    // The selector grammar used by app.js is a flat union; handle it directly.
    if (parts.length > 1) {
      output.length = 0;
      for (const root of node.__roots) for (const part of parts) collect(root, part, output);
    }
    return output;
  }
  return collect(node, selector, []);
}

function fromJson(data, parentNode) {
  const node = new DomNode(data.tag, data.attrs);
  node.textContent = data.text || "";
  if (parentNode) {
    node.parentNode = parentNode;
    parentNode.children.push(node);
  }
  for (const child of data.children || []) fromJson(child, node);
  return node;
}

function labelFor(input) {
  let current = input;
  while (current && current.tag !== "label") current = current.parentNode;
  if (!current) return null;
  const anchors = [];
  (function walk(node) {
    for (const child of node.children) {
      if (child.tag === "a") anchors.push(child);
      walk(child);
    }
  })(current);
  return {
    text: current.textContent,
    href: anchors.length ? anchors[0].getAttribute("href") : null,
  };
}

function serialize(forms) {
  return forms.map((form) => {
    const boxes = [];
    (function walk(node) {
      for (const child of node.children) {
        if (child.tag === "input" && child.type === "checkbox") {
          boxes.push({
            name: child.name || child.getAttribute("name"),
            type: child.type,
            required: child.required || !!child.getAttribute("required"),
            label: labelFor(child),
          });
        }
        walk(child);
      }
    })(form);
    return {
      checkboxes: boxes,
      submit_listeners: (form._listeners.submit || []).length,
    };
  });
}

const input = JSON.parse(fs.readFileSync(0, "utf8"));
const root = new DomNode("root", {});
const forms = input.forms.map((data) => fromJson(data, root));
const documentElement = { lang: input.lang };
const roots = [root, ...forms];
const sandbox = {
  console,
  document: {
    documentElement,
    roots,
    __roots: roots,
    querySelector(selector) { return queryAll(this, selector)[0] || null; },
    querySelectorAll(selector) { return queryAll(this, selector); },
    getElementById(id) { return this.querySelector("#" + id); },
    createElement(tag) { return new DomNode(tag, {}); },
    createTextNode(text) { const node = new DomNode("#text", {}); node.textContent = text; return node; },
    addEventListener() {},
  },
  window: { location: { pathname: "/" + (input.lang === "de" ? "" : input.lang + "/") + "kontakt.html" } },
  location: { pathname: "/kontakt.html" },
  URLSearchParams,
  AbortController,
  setTimeout,
  clearTimeout,
};
vm.runInNewContext(fs.readFileSync(path.join(__dirname, "..", "assets", "app.js"), "utf8"), sandbox, { filename: "assets/app.js" });
process.stdout.write(JSON.stringify(serialize(forms)));
