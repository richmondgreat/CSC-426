<?php
session_start();
session_destroy();
header('Location: index.html?success=loggedout');
exit();
?>