import '@warlockcode/warui-themes/tokens.css';
import './styles.css';
import { startApp } from './app/start-app';

const root = document.getElementById('app');
if (root) void startApp(root);
