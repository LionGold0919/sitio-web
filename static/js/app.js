const express = require('express');
const app = express();
const mongoose = require('mongoose');
const morgan = require('morgan');
const bodyParser = require('body-parser');
require('dotenv').config();
const cors = require('cors');




const port = process.env.port || 5000;
mongoose.connect(process.env.Database_URL, {
    useNewUrlParser: true,
    useUnifiedTopology: true
}).then(() => console.log('Base de datos conectada'))
.catch((err) => console.error('Error de conexion de base de datos', err));

app.use(cors());
app.use(morgan('dev'));

 app.use(bodyParser.json());

app.get('/', (req, res) => {
    res.send('Que tal usuario, bienvenido a mi API');
});
app.listen(port, () => {
    console.log(`El servidor esta en cruso ${port}`);
}); 