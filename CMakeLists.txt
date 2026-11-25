cmake_minimum_required(VERSION 3.24)
project(xerosere_docs VERSION 0.1.0 LANGUAGES NONE)

# The documentation is built by the xdoc tool (python/).  These targets only
# call it, so the docs build the same way with or without CMake.
#
#   cmake --build . --target html     build/html/index.html
#   cmake --build . --target pdf      build/pdf/xerosere.pdf
#   cmake --build . --target check    front matter, links, snippets, staleness
#
# Nothing is built by default: a superbuild that includes this package does
# not need pandoc or LaTeX.  Set XDOC_ALL=ON to build the HTML with "all".

option(XDOC_ALL "Build the HTML documentation as part of the default target" OFF)
set(XDOC_SOURCE_PATH "$ENV{XDOC_SOURCE_PATH}" CACHE STRING "Directories holding package sources (as the environment variable)")

find_program(XDOC xdoc)
if(NOT XDOC)
  find_program(UV uv)
  if(UV)
    set(XDOC ${UV} run --project ${CMAKE_CURRENT_SOURCE_DIR}/python xdoc)
  else()
    message(WARNING "xdoc not found: install python/ (uv pip install -e python); doc targets are disabled")
  endif()
endif()

if(XDOC)
  set(run ${CMAKE_COMMAND} -E env XDOC_SOURCE_PATH=${XDOC_SOURCE_PATH} ${XDOC} -C ${CMAKE_CURRENT_SOURCE_DIR})
  if(XDOC_ALL)
    set(all ALL)
  endif()
  add_custom_target(html ${all} COMMAND ${run} build html -o ${CMAKE_CURRENT_BINARY_DIR}/html VERBATIM)
  add_custom_target(pdf COMMAND ${run} build pdf -o ${CMAKE_CURRENT_BINARY_DIR}/pdf VERBATIM)
  add_custom_target(check COMMAND ${run} check VERBATIM)
  if(XDOC_ALL)
    install(DIRECTORY ${CMAKE_CURRENT_BINARY_DIR}/html/ DESTINATION share/doc/xerosere)
  endif()
endif()
